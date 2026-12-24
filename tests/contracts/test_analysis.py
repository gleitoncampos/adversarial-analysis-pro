import copy
import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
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

    def test_portable_manual_examples(self):
        examples = HERE.parents[1] / "templates" / "examples"
        for name in ("partial-ledger.json", "partial-report.json"):
            with self.subTest(name=name):
                validate(json.loads((examples / name).read_text(encoding="utf-8")))

    def test_captured_candidate_ledgers(self):
        results = HERE.parents[1] / "evaluation" / "results" / "candidate-bf7a93e"
        verdicts = ("robust_within_scope", "contradicted_or_infeasible", "robust_within_scope", "inconclusive")
        for index, verdict in enumerate(verdicts, start=1):
            path = results / f"candidate-{index:02}.md"
            with self.subTest(name=path.name):
                blocks = re.findall(r"(?ms)^(```|~~~)json\n(.*?)^\1[^\S\n]*$", path.read_text(encoding="utf-8"))
                self.assertEqual(len(blocks), 1)
                document = json.loads(blocks[0][1])
                validate(document)
                self.assertEqual(document["kind"], "ledger")
                self.assertEqual(document["profile"], "default")
                self.assertEqual(document["runtime"], "native")
                self.assertEqual(document["verdict"]["outcome"], verdict)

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

    def test_graph_node_resolves_to_ledger_record(self):
        self.ledger["graph"] = {
            "nodes": [{"id": "E1", "label": "Timing"}, {"id": "O99", "label": "Missing"}, {"id": "G1", "label": "Extra"}],
            "edges": [{"source": "E1", "target": "O99", "relation": "supports"}],
        }
        with self.assertRaisesRegex(ValueError, "graph node: unresolved reference O99"):
            validate(self.ledger)

    def test_id_rejects_trailing_newline(self):
        self.ledger["evidence"].append(dict(self.ledger["evidence"][0], id="E1\n"))
        with self.assertRaises(ValidationError):
            validate(self.ledger)

    def test_measured_or_estimated_usage_requires_amount(self):
        for status in ("measured", "estimated"):
            self.ledger["usage"][0].update(status=status, amount=None)
            with self.subTest(status=status), self.assertRaises(ValidationError):
                validate(self.ledger)
            self.ledger["usage"][0]["amount"] = 0
            validate(self.ledger)

    def test_non_string_kind_is_a_validation_error(self):
        self.ledger["kind"] = []
        with self.assertRaises(ValidationError):
            validate(self.ledger)

    def test_duplicate_chain_reaches_an_original(self):
        self.ledger["objections"].append(dict(self.ledger["objections"][0], id="O2"))
        self.ledger["arbitration"] = [
            dict(self.ledger["arbitration"][0], objection_id="O1", disposition="duplicate", duplicate_of="O2"),
            dict(self.ledger["arbitration"][0], objection_id="O2", disposition="duplicate", duplicate_of="O1"),
        ]
        with self.assertRaisesRegex(ValueError, "does not reach an original"):
            validate(self.ledger)

    def test_cli_rejects_non_json_constants(self):
        text = (HERE / "partial-ledger.json").read_text(encoding="utf-8").replace('"amount": null', '"amount": Infinity')
        text = text.replace('"status": "unknown"', '"status": "measured"')
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ledger.json"
            path.write_text(text, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "tools.validate_analysis", str(path)],
                cwd=HERE.parents[1], capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Non-JSON numeric constant: Infinity", result.stderr)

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
