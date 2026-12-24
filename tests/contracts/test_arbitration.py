import json
from pathlib import Path
import unittest

from tools.validate_analysis import validate


class ArbitrationTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).with_name("partial-ledger.json")
        self.ledger = json.loads(path.read_text(encoding="utf-8"))

    def test_native_cannot_claim_independent_arbitration(self):
        self.ledger["arbitration"][0]["independent_review"] = True
        with self.assertRaisesRegex(ValueError, "requires Multiagent"):
            validate(self.ledger)

    def test_agreement_without_verified_evidence_does_not_support_acceptance(self):
        self.ledger["evidence"][0]["status"] = "unverified"
        with self.assertRaisesRegex(ValueError, "needs verified evidence"):
            validate(self.ledger)

    def test_reviews_may_remain_unresolved_with_dissent(self):
        self.ledger["arbitration"][0].update(disposition="unresolved", dissent=["The timing source may cover a different snapshot."])
        self.ledger["evidence"][0]["status"] = "unverified"
        validate(self.ledger)

    def test_persuasive_objection_can_be_rejected_from_original_evidence(self):
        self.ledger["evidence"][0].update(source="Queue design", locator="R2", observation="The queue key contains tenant and name.")
        self.ledger["objections"][0].update(
            statement="Equal names imply a shared queue.",
            kind="unverified_allegation",
            hard_constraint_violation=False,
        )
        self.ledger["arbitration"][0].update(disposition="rejected", rationale="The objection ignores the tenant component of the key.")
        self.ledger["state"].update(status="running", phase="arbitrate")
        self.ledger["verdict"] = None
        validate(self.ledger)
