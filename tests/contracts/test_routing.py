from pathlib import Path
import unittest

from tools.domain_routing import MODULES, route_domain

ROOT = Path(__file__).resolve().parents[2]


class RoutingTests(unittest.TestCase):
    def test_all_invocation_modes_resolve_to_modules(self):
        for mode in MODULES:
            with self.subTest(mode=mode):
                self.assertTrue((ROOT / route_domain(mode)).is_file())

    def test_explicit_mode_has_precedence_over_inference(self):
        self.assertEqual(route_domain("architecture", inferred="code"), "references/domains/architecture.md")

    def test_generic_review_uses_a_declared_domain(self):
        self.assertEqual(route_domain("review", inferred="product"), "references/domains/product.md")
        self.assertEqual(route_domain(), "references/domains/general.md")
        self.assertEqual(route_domain("hypothesis"), "references/domains/research.md")

    def test_unknown_mode_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown invocation mode"):
            route_domain("unknown")
