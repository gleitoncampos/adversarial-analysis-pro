import json
from pathlib import Path
import unittest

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
