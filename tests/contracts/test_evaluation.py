from collections import Counter
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from evaluation import run
from tools.package_skill import build_package


class FakeSession:
    def __init__(self, cwd, timeout, environment):
        self.cwd = cwd
        self.turn_input = None
        self.events = iter([
            {"id": 4, "result": {"turn": {"id": "turn"}}},
            {"method": "item/completed", "params": {"threadId": "thread", "item": {"type": "agentMessage", "text": "Answer"}}},
            {"method": "thread/tokenUsage/updated", "params": {"threadId": "thread", "tokenUsage": {"last": {"totalTokens": 10}, "total": {"totalTokens": 42}}}},
            {"method": "turn/completed", "params": {"threadId": "thread", "turn": {"id": "turn", "status": "completed"}}},
        ])

    def send(self, method, params=None, identifier=None):
        if method == "turn/start":
            self.turn_input = params["input"]

    def response(self, identifier):
        if identifier == 2:
            path = self.cwd / ".agents" / "skills" / run.SKILL_NAME / "SKILL.md"
            skills = [{"name": run.SKILL_NAME, "enabled": True, "path": str(path)}] if path.exists() else []
            if path.exists():
                assert (path.parent / "ATTRIBUTION.md").is_file()
                assert not (path.parent / "tests").exists()
            return {"data": [{"errors": [], "skills": skills}]}
        if identifier == 3:
            return {"thread": {"id": "thread"}, "model": "test"}
        return {}

    def next_message(self):
        return next(self.events)

    def close(self):
        pass


def usage(thread, total):
    return {"method": "thread/tokenUsage/updated", "params": {"threadId": thread, "tokenUsage": {"total": {"totalTokens": total}}}}


class ScriptedSession(FakeSession):
    """Replay a scripted stream; the interrupt response follows a turn/interrupt request."""
    script = []

    def __init__(self, cwd, timeout, environment):
        super().__init__(cwd, timeout, environment)
        self.sent = []
        self.pending = list(self.script)

    def send(self, method, params=None, identifier=None):
        super().send(method, params, identifier)
        self.sent.append((method, params))
        if method == "turn/interrupt":
            self.pending[:0] = [
                {"id": 5, "result": {}},
                {"method": "turn/completed", "params": {"threadId": "thread", "turn": {"id": "turn", "status": "interrupted"}}},
            ]

    def next_message(self):
        return self.pending.pop(0)


class EvaluationTests(unittest.TestCase):
    def run_scripted(self, script, arm="baseline", **options):
        sessions = []
        def factory(*args):
            session = type("Session", (ScriptedSession,), {"script": script})(*args)
            sessions.append(session)
            return session
        case = dict(id="smoke", family="general", artifact="A1. A synthetic fact.")
        revision, package = build_package(run.ROOT, "853795d")
        with patch.object(run, "CodexSession", factory):
            record = run.run_case(case, arm, "test", package, revision, "fake-host", 1, **options)
        return record, sessions[0]

    def test_token_ceiling_interrupts_and_retains_partial_answer(self):
        script = [
            {"id": 4, "result": {"turn": {"id": "turn"}}},
            {"method": "item/completed", "params": {"threadId": "thread", "item": {"type": "agentMessage", "text": "Partial"}}},
            usage("thread", 90),
            usage("thread", 150),
            usage("thread", 400),
        ]
        record, session = self.run_scripted(script, token_ceiling=100)
        thread = next(params for method, params in session.sent if method == "thread/start")
        self.assertIs(thread["ephemeral"], True)
        self.assertEqual(record["status"], "budget_exceeded")
        self.assertEqual(record["answer"], "Partial")
        self.assertEqual(record["token_usage"]["totalTokens"], 150)
        self.assertEqual(record["token_ceiling"], 100)
        self.assertIn("150", record["error"])
        interrupts = [params for method, params in session.sent if method == "turn/interrupt"]
        self.assertEqual(interrupts, [{"threadId": "thread", "turnId": "turn"}])

    def test_without_ceiling_or_effort_turn_is_unchanged(self):
        script = [
            {"id": 4, "result": {"turn": {"id": "turn"}}},
            usage("thread", 10 ** 6),
            {"method": "item/completed", "params": {"threadId": "thread", "item": {"type": "agentMessage", "text": "Answer"}}},
            {"method": "turn/completed", "params": {"threadId": "thread", "turn": {"id": "turn", "status": "completed"}}},
        ]
        record, session = self.run_scripted(script)
        self.assertEqual(record["status"], "completed")
        self.assertIsNone(record["token_ceiling"])
        self.assertIsNone(record["effort"])
        self.assertNotIn("turn/interrupt", [method for method, _ in session.sent])
        turn = next(params for method, params in session.sent if method == "turn/start")
        self.assertNotIn("effort", turn)
        self.assertIn("complete artifact and evidence record", record["prompt"])
        self.assertIn("delegate work", record["prompt"])

    def test_effort_is_sent_with_the_turn(self):
        script = [
            {"id": 4, "result": {"turn": {"id": "turn"}}},
            {"method": "item/completed", "params": {"threadId": "thread", "item": {"type": "agentMessage", "text": "Answer"}}},
            {"method": "turn/completed", "params": {"threadId": "thread", "turn": {"id": "turn", "status": "completed"}}},
        ]
        record, session = self.run_scripted(script, effort="high")
        turn = next(params for method, params in session.sent if method == "turn/start")
        self.assertEqual(turn["effort"], "high")
        self.assertEqual(record["effort"], "high")

    def test_multiagent_records_protocol_agents_and_their_tokens(self):
        spawned = {"type": "subAgentActivity", "id": "call-1", "kind": "started", "agentThreadId": "child",
                   "agentPath": "/root/reviewer", "model": "test", "reasoningEffort": "medium"}
        wait = {"type": "collabAgentToolCall", "id": "call-2", "tool": "wait", "status": "completed",
                "senderThreadId": "thread", "receiverThreadIds": ["child"], "prompt": "secret prompt text",
                "agentsStates": {"child": {"status": "completed", "message": "agent text"}}}
        script = [
            {"id": 4, "result": {"turn": {"id": "turn"}}},
            usage("child", 60),
            {"method": "item/completed", "params": {"threadId": "thread", "item": spawned}},
            {"method": "item/completed", "params": {"threadId": "thread", "item": wait}},
            {"method": "item/completed", "params": {"threadId": "child", "item": {"type": "subAgentActivity", "id": "x", "kind": "started", "agentThreadId": "grandchild", "agentPath": "/root/x"}}},
            {"method": "item/completed", "params": {"threadId": "thread", "item": {"type": "agentMessage", "text": "Answer naming agent fake-id"}}},
            usage("thread", 50),
        ]
        record, session = self.run_scripted(script, arm="multiagent", token_ceiling=100)
        self.assertEqual(record["runtime"], "multiagent")
        self.assertIn("Default Multiagent", record["prompt"])
        self.assertIn("spawn the initial critics and the arbiter as separate agents", record["prompt"])
        self.assertNotIn("delegate", record["prompt"])
        thread = next(params for method, params in session.sent if method == "thread/start")
        self.assertIs(thread["ephemeral"], False)
        self.assertIsNotNone(record["skill_archive_sha256"])
        self.assertEqual([agent["id"] for agent in record["agents"]], ["call-1", "call-2"])
        self.assertEqual(record["agents"][0]["agentThreadId"], "child")
        self.assertEqual(record["agents"][1]["agentsStates"], {"child": "completed"})
        self.assertNotIn("prompt", record["agents"][1])
        self.assertEqual(record["agent_token_usage"], {"child": {"totalTokens": 60}})
        self.assertEqual(record["status"], "budget_exceeded")
        self.assertIn("110", record["error"])

    def test_plan_identity_covers_ceiling_and_effort(self):
        from evaluation.records import case_definition_digest
        from evaluation.run_plan import plan_workload
        cases = [dict(id="c1", artifact="A1.")]
        def plan_id(**options):
            return case_definition_digest(plan_workload(cases, ["m"], ["default"], 1, timeout_seconds=60, **options))
        identities = {plan_id(), plan_id(token_ceiling=1000), plan_id(token_ceiling=2000), plan_id(effort="high")}
        self.assertEqual(len(identities), 4)
        with self.assertRaises(ValueError):
            plan_workload(cases, ["m"], ["default"], 1, timeout_seconds=60, token_ceiling=0)

    def test_case_corpus_covers_each_family_in_each_split(self):
        cases = json.loads((run.ROOT / "evaluation" / "cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 60)
        self.assertEqual(len({case["id"] for case in cases}), len(cases))
        split_counts = Counter((case["split"], case["family"]) for case in cases)
        self.assertEqual(len(split_counts), 12)
        self.assertEqual(set(split_counts.values()), {5})
        for case in cases:
            self.assertTrue(all(anchor in case["artifact"] for anchor in case["expected"]["anchors"]))
        self.assertEqual({case["family"] for case in cases if case["split"] == "calibration"},
                         {case["family"] for case in cases if case["split"] == "evaluation"})

    def test_skill_and_baseline_send_different_input_bindings(self):
        sessions = []
        def factory(*args):
            instance = FakeSession(*args)
            sessions.append(instance)
            return instance
        case = dict(id="smoke", family="general", artifact="A1. A synthetic fact.")
        revision, package = build_package(run.ROOT, "853795d")
        with patch.object(run, "CodexSession", factory):
            for arm in ("baseline", "default"):
                result = run.run_case(case, arm, "test", package, revision, "fake-host", 1)
                self.assertEqual(result["status"], "completed")
                self.assertEqual(result["answer"], "Answer")
                self.assertEqual(result["token_usage"]["totalTokens"], 42)
                self.assertEqual(result["skill_archive_sha256"] is not None, arm == "default")
        self.assertEqual([item["type"] for item in sessions[0].turn_input], ["text"])
        self.assertEqual([item["type"] for item in sessions[1].turn_input], ["text", "skill"])

    def test_execution_failure_is_retained_without_telemetry(self):
        case = dict(id="smoke", family="general", artifact="A1. A synthetic fact.")
        with patch.object(run, "CodexSession", side_effect=run.ExecutionError("Proxy refused")):
            record = run.run_case(case, "baseline", "test", None, "rev", "fake-host", 1)
        self.assertEqual(record["status"], "failed")
        self.assertEqual(record["error"], "Proxy refused")
        self.assertIsNone(record["answer"])
        self.assertIsNone(record["token_usage"])


class ScoringTests(unittest.TestCase):
    def test_failures_and_missing_tokens_are_kept_separate(self):
        from evaluation.score import summarize
        common = dict(case_id="s1", model="test", arm="light", split="calibration")
        runs = [
            dict(common, repetition=1, status="completed", token_usage={"totalTokens": 2000}, elapsed_seconds=2),
            dict(common, repetition=2, status="completed", token_usage=None, elapsed_seconds=4),
            dict(common, repetition=3, status="failed", token_usage=None, elapsed_seconds=1),
        ]
        review = dict(common, verdict_correct=True, observed_verdict="inconclusive",
                      true_positives=1, false_positives=1, false_negatives=0,
                      severity=[1, 1], confidence=[0, 1], traceability=[1, 1], coverage=[0, 0])
        result = summarize(runs, [dict(review, repetition=1), dict(review, repetition=2)])[0]
        self.assertEqual(result["failed"], 1)
        self.assertEqual(result["precision"], 0.5)
        self.assertEqual(result["recall"], 1)
        self.assertEqual(result["verdict_consistency"], 1)
        self.assertEqual(result["token_rows"], 1)
        self.assertEqual(result["valid_findings_per_1000_tokens"], 0.5)
        self.assertIsNone(result["scores"]["coverage"])
        self.assertEqual(result["measured_cost"], [])

    def test_reports_counts_by_family_and_repetition_and_observed_consumption(self):
        from evaluation.score import summarize
        common = dict(model="test", arm="default", split="calibration", status="completed", elapsed_seconds=1)
        runs = [
            dict(common, case_id="a", family="f1", repetition=1, token_usage={"totalTokens": 1000}),
            dict(common, case_id="a", family="f1", repetition=2, token_usage={"totalTokens": 3000}),
            dict(common, case_id="b", family="f2", repetition=1, token_usage=None),
        ]
        review = dict(model="test", arm="default", split="calibration", observed_verdict="defect",
                      severity=[1, 1], confidence=[1, 1], traceability=[1, 1], coverage=[1, 1])
        reviews = [
            dict(review, case_id="a", repetition=1, verdict_correct=True, true_positives=1, false_positives=0, false_negatives=0),
            dict(review, case_id="a", repetition=2, verdict_correct=False, true_positives=0, false_positives=2, false_negatives=1),
            dict(review, case_id="b", repetition=1, verdict_correct=True, true_positives=1, false_positives=1, false_negatives=1),
        ]
        result = summarize(runs, reviews)[0]
        self.assertEqual(result["false_positives_per_scored"], 1)
        self.assertEqual((result["token_rows"], result["mean_observed_tokens"]), (2, 2000))
        self.assertEqual(result["by_family"], [
            dict(family="f1", scored=2, correct_verdicts=1, true_positives=1, false_positives=2, false_negatives=1, recall=0.5),
            dict(family="f2", scored=1, correct_verdicts=1, true_positives=1, false_positives=1, false_negatives=1, recall=0.5),
        ])
        self.assertEqual([(entry["repetition"], entry["scored"], entry["correct_verdicts"]) for entry in result["by_repetition"]],
                         [(1, 2, 2), (2, 1, 0)])

    def test_budget_exceeded_rows_stay_failed_and_unscored(self):
        from evaluation.score import summarize
        common = dict(case_id="s1", model="test", arm="multiagent", runtime="multiagent", split="calibration")
        runs = [
            dict(common, repetition=1, status="completed", elapsed_seconds=2,
                 token_usage={"totalTokens": 1000}, agent_token_usage={"child": {"totalTokens": 1000}}),
            dict(common, repetition=2, status="budget_exceeded", elapsed_seconds=1, token_usage={"totalTokens": 9000}),
        ]
        review = dict(common, verdict_correct=True, observed_verdict="defect",
                      true_positives=1, false_positives=0, false_negatives=0,
                      severity=[1, 1], confidence=[1, 1], traceability=[1, 1], coverage=[1, 1])
        result = summarize(runs, [dict(review, repetition=1)])[0]
        self.assertEqual(result["runtime"], "multiagent")
        self.assertEqual((result["attempted"], result["failed"], result["budget_exceeded"]), (2, 1, 1))
        self.assertEqual(result["scored"], 1)
        self.assertEqual(result["valid_findings_per_1000_tokens"], 0.5)

    def test_measured_cost_includes_unscored_and_failed_runs(self):
        from evaluation.score import summarize
        common = dict(case_id="s1", model="test", arm="light", split="calibration")
        cost = dict(provider="p", unit="usd", amount=2)
        runs = [
            dict(common, repetition=1, status="completed", measured_cost=cost, elapsed_seconds=2),
            dict(common, repetition=2, status="failed", measured_cost=cost, elapsed_seconds=1),
        ]
        result = summarize(runs, [])[0]
        self.assertEqual(result["measured_cost"], [dict(provider="p", unit="usd", rows=2, total=4)])
