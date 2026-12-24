import unittest

from tools.check_workflow import RunOutcome, check_trace

ROUND = ["contest", "verify", "arbitrate", "gate"]
START = ["scope", "decompose"]
END = ["conclude"]
COMPLETE = RunOutcome("complete", verdict="robust_within_scope")
PARTIAL = RunOutcome("partial", reason="Evidence unavailable.")
ADVERSE = RunOutcome("partial", "contradicted_or_infeasible", "Rollback evidence unavailable.", True)


class WorkflowTests(unittest.TestCase):
    def test_profile_caps(self):
        for profile, cap in (("light", 1), ("default", 2), ("heavy", 3)):
            with self.subTest(profile=profile):
                self.assertEqual(check_trace(START + ROUND * cap + END, profile, COMPLETE), cap)
                with self.assertRaisesRegex(ValueError, "Round limit exceeded"):
                    check_trace(START + ROUND * (cap + 1) + END, profile, COMPLETE)

    def test_interrupted_round_is_charged(self):
        self.assertEqual(check_trace(START + ["contest"] + END, "light", PARTIAL), 1)

    def test_resume_keeps_prior_rounds(self):
        self.assertEqual(check_trace(START + ROUND + END, "default", COMPLETE, previous_rounds=1), 2)
        with self.assertRaisesRegex(ValueError, "Round limit exceeded"):
            check_trace(START + ROUND + END, "light", COMPLETE, previous_rounds=1)

    def test_replayed_interrupted_round_is_charged_once(self):
        self.assertEqual(check_trace(START + ROUND + END, "light", COMPLETE, interrupted_round=True), 1)
        with self.assertRaisesRegex(ValueError, "Round limit exceeded"):
            check_trace(START + ROUND * 2 + END, "light", COMPLETE, interrupted_round=True)

    def test_interrupted_round_stays_charged_on_exit_before_contest(self):
        self.assertEqual(check_trace(START + END, "light", PARTIAL, interrupted_round=True), 1)
        with self.assertRaisesRegex(ValueError, "Round limit exceeded"):
            check_trace(START + END, "light", PARTIAL, previous_rounds=1, interrupted_round=True)

    def test_lower_authorized_cap(self):
        with self.assertRaisesRegex(ValueError, "Round limit exceeded"):
            check_trace(START + ROUND + END, "heavy", COMPLETE, authorized_rounds=0)

    def test_cannot_skip_verification(self):
        with self.assertRaisesRegex(ValueError, "contest -> arbitrate"):
            check_trace(START + ["contest", "arbitrate", "gate"] + END, "default", COMPLETE)

    def test_cannot_complete_from_scope(self):
        with self.assertRaisesRegex(ValueError, "scope -> conclude"):
            check_trace(["scope", "conclude"], "default", COMPLETE)

    def test_cannot_restart_a_terminal_trace(self):
        with self.assertRaisesRegex(ValueError, "conclude -> scope"):
            check_trace(START + ROUND + END + START + ROUND + END, "default", COMPLETE)

    def test_complete_requires_recognized_verdict(self):
        for verdict in (None, "invalid"):
            with self.subTest(verdict=verdict), self.assertRaisesRegex(ValueError, "recognized verdict"):
                check_trace(START + ROUND + END, "default", RunOutcome("complete", verdict))

    def test_early_block_requires_reason(self):
        self.assertEqual(check_trace(["scope", "conclude"], "default", RunOutcome("blocked", reason="No target.")), 0)
        with self.assertRaisesRegex(ValueError, "requires a reason"):
            check_trace(["scope", "conclude"], "default", RunOutcome("blocked"))

    def test_partial_preserves_adverse_verdict(self):
        trace = START + ROUND[:-1] + END
        self.assertEqual(check_trace(trace, "default", ADVERSE), 1)
        favorable = RunOutcome("partial", "viable_with_conditions", "Missing rollback evidence.", True)
        with self.assertRaisesRegex(ValueError, "adverse verdict"):
            check_trace(trace, "default", favorable)


if __name__ == "__main__":
    unittest.main()
