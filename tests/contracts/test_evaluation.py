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


class EvaluationTests(unittest.TestCase):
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
