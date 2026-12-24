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
