import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from evaluation import claude_code, run
from tools.package_skill import build_package

CASE = dict(id="smoke", family="general", artifact="A1. A synthetic fact.")


def init(skills=()):
    return {"type": "system", "subtype": "init", "model": "claude-test", "skills": list(skills)}


def assistant(identifier, text=None, parent=None, **usage):
    content = [{"type": "text", "text": text}] if text else [{"type": "thinking", "thinking": "hidden"}]
    return {"type": "assistant", "parent_tool_use_id": parent,
            "message": {"id": identifier, "content": content, "usage": usage}}


def result(text, model_total=None, subtype="success", is_error=False, **usage):
    message = {"type": "result", "subtype": subtype, "is_error": is_error, "result": text, "usage": usage}
    if model_total is not None:
        message["modelUsage"] = {"claude-test": {"inputTokens": model_total}}
    return message


class ScriptedProcess:
    script = []
    instances = []

    def __init__(self, arguments, cwd, timeout):
        self.arguments, self.cwd = arguments, cwd
        self.skill_installed = (cwd / ".claude" / "skills" / run.SKILL_NAME / "SKILL.md").is_file()
        self.pending = list(self.script)
        self.closed = False
        ScriptedProcess.instances.append(self)

    def next_message(self):
        return self.pending.pop(0) if self.pending else None

    def close(self):
        self.closed = True


class ClaudeCodeRunnerTests(unittest.TestCase):
    def execute(self, script, arm="baseline", **options):
        ScriptedProcess.instances = []
        process = type("Process", (ScriptedProcess,), {"script": script})
        revision, package = build_package(run.ROOT, "853795d")
        with patch.object(claude_code, "ClaudeProcess", process):
            record = claude_code.run_case(CASE, arm, "claude-test", package, revision, "claude-code fixture", 5, **options)
        return record, ScriptedProcess.instances[0]

    def test_native_skill_arm_installs_and_invokes_the_skill_explicitly(self):
        script = [init([run.SKILL_NAME]), assistant("m1", "Draft", input_tokens=10, output_tokens=5),
                  result("Final", model_total=15, input_tokens=10, output_tokens=5)]
        record, process = self.execute(script, arm="default", effort="medium")
        self.assertEqual(record["status"], "completed")
        self.assertEqual(record["answer"], "Final")
        self.assertTrue(process.skill_installed)
        self.assertTrue(record["prompt"].startswith(f"/{run.SKILL_NAME} "))
        self.assertIn("Default Native", record["prompt"])
        self.assertIs(record["skill_discovered"], True)
        self.assertEqual(record["selected_model"], "claude-test")
        self.assertEqual(record["token_usage"]["totalTokens"], 15)
        self.assertEqual(record["agent_token_usage"], {})
        arguments = process.arguments
        self.assertEqual(arguments[arguments.index("--tools") + 1], "Read,Glob,Grep")
        self.assertEqual(arguments[arguments.index("--effort") + 1], "medium")
        self.assertEqual(arguments[arguments.index("--setting-sources") + 1], "project")
        self.assertIn("--strict-mcp-config", arguments)
        self.assertTrue(process.closed)

    def test_baseline_has_no_skill_and_shares_the_codex_prompt(self):
        script = [init(), result("Answer", input_tokens=3, cache_read_input_tokens=7, output_tokens=2)]
        record, process = self.execute(script)
        self.assertEqual(record["status"], "completed")
        self.assertFalse(process.skill_installed)
        self.assertEqual(record["prompt"], run.build_prompt("baseline", CASE["artifact"]))
        self.assertNotIn("--effort", process.arguments)
        self.assertEqual(record["token_usage"]["cachedInputTokens"], 7)
        self.assertEqual(record["token_usage"]["totalTokens"], 12)
        self.assertIsNone(record["skill_archive_sha256"])

    def test_discovery_mismatch_fails_the_attempt(self):
        record, _ = self.execute([init([run.SKILL_NAME]), result("Answer")])
        self.assertEqual(record["status"], "failed")
        self.assertIn("discovery", record["error"])
        record, _ = self.execute([init(), result("Answer")], arm="light")
        self.assertEqual(record["status"], "failed")

    def test_ceiling_stops_the_session_and_keeps_the_partial_answer(self):
        script = [init(), assistant("m1", "Partial", input_tokens=60), assistant("m1", input_tokens=60, output_tokens=10),
                  assistant("m2", input_tokens=50), result("Never read", input_tokens=500)]
        record, process = self.execute(script, token_ceiling=100)
        self.assertEqual(record["status"], "budget_exceeded")
        self.assertEqual(record["answer"], "Partial")
        self.assertEqual(record["token_usage"]["totalTokens"], 120)
        self.assertIn("120", record["error"])
        self.assertTrue(process.closed)
        self.assertEqual(len(process.pending), 1)

    def test_multiagent_keeps_host_agent_ids_and_last_result(self):
        started = {"type": "system", "subtype": "task_started", "task_id": "a1", "tool_use_id": "t1",
                   "subagent_type": "general-purpose", "task_type": "local_agent", "prompt": "secret prompt",
                   "description": "Critic"}
        done = {"type": "system", "subtype": "task_notification", "task_id": "a1", "tool_use_id": "t1",
                "status": "completed", "summary": "agent text"}
        script = [init([run.SKILL_NAME]), started, done,
                  assistant("sub", "Sub-agent text", parent="t1", input_tokens=10 ** 6),
                  result("Waiting for agents", input_tokens=20), result("Final verdict", model_total=100, input_tokens=30)]
        record, process = self.execute(script, arm="multiagent", token_ceiling=90)
        self.assertEqual(process.arguments[process.arguments.index("--tools") + 1], "Read,Glob,Grep,Agent")
        self.assertIn("Default Multiagent", record["prompt"])
        self.assertEqual([agent["task_id"] for agent in record["agents"]], ["a1", "a1"])
        self.assertEqual(record["agents"][1]["status"], "completed")
        self.assertNotIn("secret prompt", json.dumps(record["agents"]))
        self.assertNotIn("agent text", json.dumps(record["agents"]))
        self.assertEqual(record["answer"], "Final verdict")
        self.assertEqual(record["token_usage"]["totalTokens"], 50)
        self.assertEqual(record["agent_token_usage"], {"subagents": {"totalTokens": 50}})
        self.assertEqual(record["status"], "budget_exceeded")
        self.assertIn("100", record["error"])

    def test_error_result_and_missing_result_are_failures(self):
        record, _ = self.execute([init(), result("You've hit your limit", subtype="success", is_error=True)])
        self.assertEqual(record["status"], "failed")
        self.assertIn("limit", record["error"])
        record, _ = self.execute([init()])
        self.assertEqual(record["status"], "failed")
        self.assertIn("without a result", record["error"])


class HarnessSelectionTests(unittest.TestCase):
    def run_main(self, *extra):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "runs.jsonl"
            args = ["run.py", "--revision", "853795d", "--split", "calibration", "--model", "fixture",
                    "--case", "capacity-clean", "--arm", "baseline", "--output", str(output), *extra]
            with patch("sys.argv", args), patch.object(run, "codex_version", return_value="codex fixture"), \
                 patch.object(claude_code, "claude_version", return_value="claude-code fixture"), \
                 patch.object(run, "run_case", return_value={"status": "completed"}) as codex, \
                 patch.object(claude_code, "run_case", return_value={"status": "completed"}) as claude:
                with self.assertRaises(SystemExit):
                    run.main()
            row = json.loads(output.read_text(encoding="utf-8"))
        return row, codex.call_count, claude.call_count

    def test_harness_selects_the_host_and_enters_the_plan_identity(self):
        codex_row, codex_calls, claude_calls = self.run_main()
        self.assertEqual((codex_row["host"], codex_calls, claude_calls), ("codex fixture", 1, 0))
        claude_row, codex_calls, claude_calls = self.run_main("--harness", "claude-code")
        self.assertEqual((claude_row["host"], codex_calls, claude_calls), ("claude-code fixture", 0, 1))
        self.assertNotEqual(codex_row["plan_id"], claude_row["plan_id"])


class ClaudeSmokeInstallTests(unittest.TestCase):
    def smoke(self, *extra, turn=None):
        from contextlib import redirect_stdout
        from io import StringIO
        from evaluation import smoke_install
        output = StringIO()
        args = ["smoke_install", "--revision", "853795d", "--harness", "claude-code", *extra]
        with patch("sys.argv", args), patch.object(claude_code, "claude_version", return_value="claude-code fixture"), \
             patch.object(claude_code, "run_case", return_value=turn) as execute, \
             patch.object(smoke_install, "clean_discovery", side_effect=AssertionError("Codex used")), \
             redirect_stdout(output):
            with self.assertRaises(SystemExit) as exit_status:
                smoke_install.main()
        return exit_status.exception.code, output.getvalue(), execute

    def test_claude_smoke_validates_the_ledger_without_codex(self):
        answer = (run.ROOT / "evaluation/results/candidate-bf7a93e/candidate-01.md").read_text(encoding="utf-8")
        turn = dict(status="completed", skill_discovered=True, invocation_acknowledged=True, answer=answer, error=None)
        code, output, execute = self.smoke("--invoke-model", "claude-test", turn=turn)
        result = json.loads(output)
        self.assertEqual(code, 0)
        self.assertEqual((result["status"], result["discovered"], result["host"]), ("passed", True, "claude-code fixture"))
        self.assertEqual(execute.call_args.args[1], "default")
        failed = dict(turn, answer="The plan is robust.")
        code, output, _ = self.smoke("--invoke-model", "claude-test", turn=failed)
        self.assertEqual((code, json.loads(output)["status"]), (1, "failed"))

    def test_claude_smoke_requires_a_model_turn(self):
        from contextlib import redirect_stderr
        from io import StringIO
        with redirect_stderr(StringIO()):
            code, _, execute = self.smoke()
        self.assertEqual(code, 2)
        execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
