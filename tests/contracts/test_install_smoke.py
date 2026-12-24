import json
from pathlib import Path
import unittest
from unittest.mock import Mock

from evaluation.run import ExecutionError, discover_skill
from evaluation.smoke_install import validate_delivered_ledger

ROOT = Path(__file__).resolve().parents[2]


class InstallSmokeTests(unittest.TestCase):
    def test_discovery_checks_exact_enabled_path(self):
        path = ROOT / "SKILL.md"
        session = Mock()
        entry = {"name": "adversarial-analysis-pro", "enabled": True, "path": str(path)}
        session.response.side_effect = [{}, {"data": [{"errors": [], "skills": [entry]}]}]
        self.assertTrue(discover_skill(session, ROOT, path))
        session.response.side_effect = [{}, {"data": [{"errors": [], "skills": [dict(entry, enabled=False)]}]}]
        with self.assertRaisesRegex(ExecutionError, "disabled"):
            discover_skill(session, ROOT, path)
        session.response.side_effect = [{}, {"data": [{"errors": [], "skills": [dict(entry, path=str(ROOT / "README.md"))]}]}]
        with self.assertRaisesRegex(ExecutionError, "differs"):
            discover_skill(session, ROOT, path)

    def test_skill_points_default_ledger_at_the_record_shapes(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        example = "templates/examples/partial-ledger.json"
        self.assertTrue((ROOT / example).is_file())
        self.assertGreaterEqual(text.count(example), 2)
        self.assertIn("exactly one fenced `json` block", text)
        self.assertIn("check every record against `schemas/analysis-v1.schema.json`", text)
        schema = json.loads((ROOT / "schemas/analysis-v1.schema.json").read_text(encoding="utf-8"))
        fields = schema["$defs"]["target"]["required"]
        named = ", ".join(f"`{field}`" for field in fields[:-1]) + f" and `{fields[-1]}`"
        self.assertIn(f"`target` is an object with exactly {named}", text)

    def test_live_smoke_accepts_structured_clean_verdict(self):
        path = ROOT / "evaluation/results/candidate-bf7a93e/candidate-01.md"
        self.assertTrue(validate_delivered_ledger(path.read_text(encoding="utf-8")))

    def test_live_smoke_rejects_missing_ledger_and_wrong_verdict(self):
        with self.assertRaisesRegex(ValueError, "fenced JSON"):
            validate_delivered_ledger("The plan is robust.")
        example = json.loads((ROOT / "templates/examples/partial-ledger.json").read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError, "clean schedule"):
            validate_delivered_ledger(f"```json\n{json.dumps(example)}\n```")
