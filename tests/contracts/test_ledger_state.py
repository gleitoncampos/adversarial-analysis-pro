import json
from pathlib import Path
import unittest

from jsonschema import ValidationError

from tools.validate_analysis import validate

HERE = Path(__file__).resolve().parent


class LedgerStateTests(unittest.TestCase):
    def setUp(self):
        self.ledger = json.loads((HERE / "partial-ledger.json").read_text(encoding="utf-8"))

    def test_terminal_with_findings_requires_target_runtime_and_verdict(self):
        for field in ("target", "runtime", "verdict"):
            with self.subTest(field=field), self.assertRaises(ValidationError):
                validate(dict(self.ledger, **{field: None}))

    def test_terminal_phase_and_stop_reason_are_required(self):
        for details in ({"phase": "verify"}, {"reason": "  "}, {"reason": None}):
            state = dict(self.ledger["state"], **details)
            with self.subTest(details=details), self.assertRaises(ValidationError):
                validate(dict(self.ledger, state=state))

    def test_blocked_scope_report_preserves_unknown_target_and_verdict(self):
        report = json.loads((HERE / "partial-report.json").read_text(encoding="utf-8"))
        report.update(target=None, verdict=None, findings=[], evidence=[], coverage=[],
                      state={"status": "blocked", "phase": "conclude", "reason": "Target was unavailable."})
        validate(report)

    def test_running_arbitration_can_precede_verdict(self):
        self.ledger["state"].update(status="running", phase="arbitrate", reason=None)
        self.ledger["verdict"] = None
        validate(self.ledger)

    def test_running_ledger_cannot_keep_a_verdict_contradicting_a_hard_violation(self):
        self.ledger["state"].update(status="running", phase="arbitrate", reason=None)
        self.ledger["verdict"]["outcome"] = "inconclusive"
        with self.assertRaisesRegex(ValueError, "contradicted_or_infeasible verdict"):
            validate(self.ledger)

    def test_running_ledger_at_conclude_needs_a_verdict_for_a_hard_violation(self):
        self.ledger["state"].update(status="running", phase="conclude", reason=None)
        self.ledger["verdict"] = None
        with self.assertRaisesRegex(ValueError, "contradicted_or_infeasible verdict"):
            validate(self.ledger)

    def test_blocked_ledger_with_a_confirmed_hard_violation_is_told_to_use_partial(self):
        self.ledger["state"].update(status="blocked")
        with self.assertRaisesRegex(ValueError, "use partial, not blocked"):
            validate(self.ledger)

    def test_numbers_and_profile_cap(self):
        self.ledger["profile"] = "light"
        self.ledger["rounds"].append(dict(number=1, summary="Duplicate"))
        with self.assertRaisesRegex(ValueError, "consecutive"):
            validate(self.ledger)
        self.ledger["rounds"][-1].update(number=2, summary="Excess")
        with self.assertRaisesRegex(ValueError, "profile round limit"):
            validate(self.ledger)

    def test_graph_record_ids_have_to_resolve_outside_the_graph(self):
        self.ledger["graph"]["nodes"] = [{"id": "E99", "label": "Unknown evidence"}]
        with self.assertRaisesRegex(ValueError, "graph node: unresolved reference E99"):
            validate(self.ledger)
        self.ledger["graph"]["nodes"] = [{"id": "G1", "label": "Proposed mitigation"}]
        validate(self.ledger)
