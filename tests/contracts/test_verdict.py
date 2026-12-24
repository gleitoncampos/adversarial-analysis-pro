import json
from pathlib import Path
import unittest

from jsonschema import ValidationError

from tools.validate_analysis import validate
from tools.verdict import decide_verdict


class VerdictTests(unittest.TestCase):
    def test_hard_constraint_dominates_gap_and_possible_conditions(self):
        facts = {"confirmed_hard_violation": True, "material_gap": True, "supported_conditions": True}
        self.assertEqual(decide_verdict(**facts), "contradicted_or_infeasible")

    def test_gap_blocks_conditioned_verdict(self):
        self.assertEqual(decide_verdict(material_gap=True, supported_conditions=True), "inconclusive")

    def test_other_verdicts(self):
        scenarios = (
            ({"pivotal_claim_refuted": True}, "contradicted_or_infeasible"),
            ({"material_compromise": True}, "materially_compromised"),
            ({"supported_conditions": True}, "viable_with_conditions"),
            ({}, "robust_within_scope"),
        )
        for facts, expected in scenarios:
            with self.subTest(facts=facts):
                self.assertEqual(decide_verdict(**facts), expected)

    def test_partial_ledger_cannot_approve_a_confirmed_violation(self):
        ledger = json.loads(Path(__file__).with_name("partial-ledger.json").read_text(encoding="utf-8"))
        ledger["verdict"]["outcome"] = "viable_with_conditions"
        with self.assertRaisesRegex(ValueError, "Confirmed hard constraint"):
            validate(ledger)

    def test_hard_flag_requires_a_proven_objection_kind(self):
        for kind in ("unverified_allegation", "plausible_risk"):
            ledger = json.loads(Path(__file__).with_name("partial-ledger.json").read_text(encoding="utf-8"))
            ledger["objections"][0]["kind"] = kind
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "proven objection kind"):
                validate(ledger)

    def test_missing_verdict_is_rejected_only_at_conclude(self):
        ledger = json.loads(Path(__file__).with_name("partial-ledger.json").read_text(encoding="utf-8"))
        ledger["verdict"] = None
        # A terminal ledger may reject the missing verdict in the schema or in the reference check.
        with self.assertRaises((ValueError, ValidationError)):
            validate(ledger)
        ledger["state"] = {"status": "running", "phase": "arbitrate", "reason": None}
        validate(ledger)
