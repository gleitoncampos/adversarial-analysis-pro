from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from evaluation import run
from evaluation.run_plan import plan_workload, select_cases

CASES = [
    dict(id="one", split="calibration", artifact="A first case", family="general",
         expected={"verdict": "robust_within_scope", "findings": [], "anchors": []}),
    dict(id="two", split="evaluation", artifact="A second case", family="general",
         expected={"verdict": "inconclusive", "findings": [], "anchors": []}),
]


class RunPlanTests(unittest.TestCase):
    def test_counts_products_and_applies_attempt_cap(self):
        self.assertEqual(plan_workload(CASES, ["model"], ["baseline", "heavy"], 3, 12, timeout_seconds=10)["planned_attempts"], 12)
        with self.assertRaisesRegex(ValueError, "exceed the authorized"):
            plan_workload(CASES, ["model"], ["baseline", "heavy"], 3, 11, timeout_seconds=10)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            plan_workload(CASES, ["model"], ["baseline", "heavy"], 3, 0, timeout_seconds=10)

    def test_rejects_duplicate_arms_and_mixed_splits(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            plan_workload(CASES, ["model"], ["heavy", "heavy"], 1, timeout_seconds=10)
        with self.assertRaisesRegex(ValueError, "chosen split"):
            select_cases(CASES, "evaluation", ["one"])

    def test_rejects_same_source_or_artifact_across_splits(self):
        with self.assertRaisesRegex(ValueError, "source group crosses"):
            select_cases([dict(case, source_group="s1") for case in CASES], "evaluation")
        with self.assertRaisesRegex(ValueError, "duplicate artifact crosses"):
            select_cases([CASES[0], dict(CASES[1], artifact=" A FIRST case  ")], "evaluation")

    def test_stops_after_retaining_first_failed_attempt(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "runs.jsonl"
            args = ["run.py", "--revision", "853795d", "--split", "calibration", "--model", "fixture",
                    "--case", "capacity-clean", "--arm", "baseline", "--arm", "default",
                    "--stop-on-failure", "--output", str(output)]
            with patch("sys.argv", args), patch.object(run, "codex_version", return_value="fixture"), \
                 patch.object(run, "run_case", return_value={"status": "failed"}) as execute:
                with self.assertRaises(SystemExit) as failure:
                    run.main()
            self.assertEqual(failure.exception.code, 1)
            self.assertEqual(execute.call_count, 1)
            self.assertEqual(len(output.read_text(encoding="utf-8").splitlines()), 1)
