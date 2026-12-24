import json
from pathlib import Path
import unittest

from tools.coverage_map import coverage_gaps, inspection_plan
from tools.validate_analysis import validate


def unit(name, *, criticality="normal", status="not_inspected", dependencies=(), in_scope=True):
    return dict(unit=name, criticality=criticality, status=status, dependencies=list(dependencies), in_scope=in_scope)


class CoverageTests(unittest.TestCase):
    def test_late_appendix_follows_cross_unit_dependency(self):
        intro = unit("overview", status="inspected")
        fillers = [unit(f"section-{number}") for number in range(30)]
        service = unit("critical-service", criticality="critical", dependencies=["appendix-quota"])
        appendix = unit("appendix-quota", in_scope=False)
        self.assertEqual(inspection_plan([intro, service, *fillers, appendix]), ["critical-service", "appendix-quota"])

    def test_out_of_scope_critical_unit_is_not_a_root(self):
        units = [unit("service", criticality="critical"), unit("outside", criticality="critical", in_scope=False)]
        self.assertEqual(inspection_plan(units), ["service"])

    def test_shared_dependency_is_planned_once(self):
        first = unit("first", criticality="critical", dependencies=["quota"])
        second = unit("second", criticality="critical", dependencies=["quota"])
        self.assertEqual(inspection_plan([first, second, unit("quota")]).count("quota"), 1)

    def test_unknown_dependency_is_invalid(self):
        with self.assertRaisesRegex(ValueError, "unknown dependency"):
            coverage_gaps([unit("service", dependencies=["missing"])])

    def test_gap_rejects_blanket_approval(self):
        path = Path(__file__).with_name("partial-report.json")
        report = json.loads(path.read_text(encoding="utf-8"))
        report["verdict"]["outcome"] = "robust_within_scope"
        with self.assertRaisesRegex(ValueError, "incomplete in-scope coverage"):
            validate(report)


class LargeArtifactTests(unittest.TestCase):
    """Synthetic large artifact whose material failure sits in a late appendix."""

    def setUp(self):
        folder = Path(__file__).with_name("large-artifact")
        text = (folder / "rollout.md").read_text(encoding="utf-8")
        self.sections = [block.split("\n\n", 1) for block in text.split("\n## ")[1:]]
        self.expected = json.loads((folder / "expected.json").read_text(encoding="utf-8"))

    def inventory(self):
        units = []
        for position, (heading, body) in enumerate(self.sections):
            dependencies = [name for name, _ in self.sections if name.startswith("Appendix C") and "see Appendix C" in body]
            units.append(dict(
                unit(heading, criticality="critical" if dependencies else "normal",
                     status="inspected" if position == 0 else "not_inspected", dependencies=dependencies),
                rationale="Opening section read." if position == 0 else "Not read yet.",
                revision="fixture-large-1", locator=heading,
            ))
        return units

    def test_failure_is_outside_the_first_section(self):
        headings = [heading for heading, _ in self.sections]
        bodies = dict(self.sections)
        self.assertGreaterEqual(len(headings), 15)
        for locator in self.expected["locators"]:
            self.assertGreater(headings.index(locator), 0)
        for figure in ("650", "500", "1000"):
            self.assertNotIn(figure, bodies[headings[0]])
        self.assertIn("650 requests per second", bodies["4. Ingest service"])
        self.assertIn("500 requests per second", bodies["5. Billing service"])
        self.assertIn("at most 1000 requests per second", bodies["Appendix C. Shared regional gateway"])
        self.assertEqual(self.expected["verdict"], "contradicted_or_infeasible")
        self.assertEqual(self.expected["host_evaluation"], "unexecuted")

    def test_plan_reaches_every_expected_locator(self):
        self.assertEqual(
            inspection_plan(self.inventory()),
            ["4. Ingest service", "Appendix C. Shared regional gateway", "5. Billing service"],
        )

    def test_first_section_only_review_cannot_approve(self):
        report = json.loads(Path(__file__).with_name("partial-report.json").read_text(encoding="utf-8"))
        report["coverage"] = self.inventory()
        report["verdict"]["outcome"] = "robust_within_scope"
        with self.assertRaisesRegex(ValueError, "Appendix C. Shared regional gateway"):
            validate(report)
