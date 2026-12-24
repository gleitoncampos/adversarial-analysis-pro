import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from evaluation import run
from evaluation.resume import read_previous_attempts
from evaluation.score import read_jsonl


class RunnerResumeTests(unittest.TestCase):
    def test_resume_preserves_failure_identity_and_executes_only_remaining_arms(self):
        with TemporaryDirectory() as directory:
            first = Path(directory) / "first.jsonl"
            followup = Path(directory) / "resumed.jsonl"
            args = ["run.py", "--revision", "853795d", "--split", "calibration", "--model", "fixture",
                    "--case", "capacity-clean", "--arm", "baseline", "--arm", "default",
                    "--stop-on-failure"]
            with (patch("sys.argv", args + ["--output", str(first)]),
                  patch.object(run, "codex_version", return_value="fixture"),
                  patch.object(run, "run_case", return_value={"status": "failed"})):
                with self.assertRaises(SystemExit) as stopped:
                    run.main()
            self.assertEqual(stopped.exception.code, 1)
            original = first.read_bytes()
            with (patch("sys.argv", args + ["--resume-from", str(first), "--output", str(followup)]),
                  patch.object(run, "codex_version", return_value="fixture"),
                  patch.object(run, "run_case", return_value={"status": "completed"}) as execute):
                with self.assertRaises(SystemExit) as resumed:
                    run.main()
            self.assertEqual(resumed.exception.code, 1)
            self.assertEqual(first.read_bytes(), original)
            self.assertEqual(execute.call_count, 1)
            self.assertEqual(execute.call_args.args[1], "default")
            rows = read_jsonl(followup)
            self.assertEqual(rows[0], read_jsonl(first)[0])
            self.assertEqual(rows[1]["ordinal"], 2)
            self.assertEqual(rows[0]["batch_id"], rows[1]["batch_id"])

    def test_incompatible_out_of_order_or_truncated_prefix_is_refused(self):
        attempt = dict(case_id="one", arm="baseline")
        row = dict(attempt, ordinal=1, plan_id="p", host="h", batch_id="b", planned_attempts=1,
                   run_id="r", status="completed")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "previous.jsonl"
            for altered in (dict(row, ordinal=2), dict(row, arm="heavy"), dict(row, host="other"),
                            dict(row, plan_id="changed")):
                with self.subTest(altered=altered), self.assertRaises(ValueError):
                    path.write_text(json.dumps(altered) + "\n", encoding="utf-8")
                    read_previous_attempts(path, [attempt], plan_id="p", host="h")
            second = dict(attempt, arm="heavy")
            path.write_text(json.dumps(dict(row, planned_attempts=2)) + "\n"
                            + json.dumps(dict(row, **second, ordinal=2, planned_attempts=2)) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "repeated run identity"):
                read_previous_attempts(path, [attempt, second], plan_id="p", host="h")
            path.write_text('{"truncated":', encoding="utf-8")
            with self.assertRaises(ValueError):
                read_previous_attempts(path, [attempt], plan_id="p", host="h")

    def test_budget_exceeded_prefix_is_retained_as_a_failure(self):
        attempt = dict(case_id="one", arm="multiagent")
        row = dict(attempt, ordinal=1, plan_id="p", host="h", batch_id="b", planned_attempts=1,
                   run_id="r", status="budget_exceeded")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "previous.jsonl"
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            rows, batch_id = read_previous_attempts(path, [attempt], plan_id="p", host="h")
        self.assertEqual((rows[0]["status"], batch_id), ("budget_exceeded", "b"))
