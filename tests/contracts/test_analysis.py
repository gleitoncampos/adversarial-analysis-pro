import copy
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator, ValidationError

from tools.validate_analysis import SCHEMA, validate

HERE = Path(__file__).resolve().parent


class AnalysisContractTests(unittest.TestCase):
    def setUp(self):
        self.ledger = json.loads((HERE / "partial-ledger.json").read_text(encoding="utf-8"))

    def test_schema_and_examples(self):
        Draft202012Validator.check_schema(json.loads(SCHEMA.read_text(encoding="utf-8")))
        for path in (HERE / "partial-ledger.json", HERE / "partial-report.json", HERE.parents[1] / "templates" / "ledger.json"):
            with self.subTest(path=path.name):
                validate(json.loads(path.read_text(encoding="utf-8")))

    def test_required_evidence_and_objection_fields(self):
        for collection, field in (("evidence", "locator"), ("objections", "impact")):
            document = copy.deepcopy(self.ledger)
            del document[collection][0][field]
            with self.subTest(field=field), self.assertRaises(ValidationError):
                validate(document)

    def test_invalid_schema_version(self):
        self.ledger["schema_version"] = "2.0.0"
        with self.assertRaises(ValidationError):
            validate(self.ledger)

    def test_orphan_evidence(self):
        self.ledger["objections"][0]["evidence_ids"] = ["E99"]
        with self.assertRaisesRegex(ValueError, "unresolved reference E99"):
            validate(self.ledger)

    def test_orphan_graph_endpoint(self):
        self.ledger["graph"] = {
            "nodes": [{"id": "E1", "label": "Timing"}],
            "edges": [{"source": "E1", "target": "O99", "relation": "supports"}],
        }
        with self.assertRaisesRegex(ValueError, "unresolved reference O99"):
            validate(self.ledger)

    def test_duplicate_evidence_id(self):
        self.ledger["evidence"].append(self.ledger["evidence"][0])
        with self.assertRaisesRegex(ValueError, "Duplicate id: E1"):
            validate(self.ledger)

    def test_arbitration_targets_existing_objection(self):
        self.ledger["arbitration"][0]["objection_id"] = "O99"
        with self.assertRaisesRegex(ValueError, "unresolved reference O99"):
            validate(self.ledger)

    def test_partial_and_adverse_verdict_are_separate_fields(self):
        validate(self.ledger)
        self.assertEqual(self.ledger["state"]["status"], "partial")
        self.assertEqual(self.ledger["verdict"]["outcome"], "contradicted_or_infeasible")


if __name__ == "__main__":
    unittest.main()
