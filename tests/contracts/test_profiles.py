import unittest

from tools.profile_contract import BASE, DEFAULT, check_profile


class ProfileTests(unittest.TestCase):
    def test_light_can_focus_on_one_dimension(self):
        check_profile("light", ["Does the plan fit the window?"], BASE)

    def test_duplicate_perspectives_do_not_count(self):
        questions = ["Does the plan fit?", " Does  the plan fit. "]
        with self.assertRaisesRegex(ValueError, "Duplicate perspective"):
            check_profile("light", ["Does the plan fit?", "Does the plan fit ?"], BASE)
        with self.assertRaisesRegex(ValueError, "Duplicate perspective"):
            check_profile("light", questions, BASE)

    def test_light_rejects_irrelevant_modules(self):
        with self.assertRaisesRegex(ValueError, "irrelevant modules"):
            check_profile("light", ["Does the plan fit?"], BASE, modules=["research"])

    def test_default_requires_structured_ledger_and_material_dimensions(self):
        with self.assertRaisesRegex(ValueError, "ledger, material_dimensions"):
            check_profile("default", ["Does the plan fit?"], BASE | {"adjudication"})
        check_profile("default", ["Does the plan fit?"], DEFAULT)

    def test_heavy_checks_dependencies_coverage_and_sensitivity(self):
        heavy = DEFAULT | {"coverage_map", "dependency_graph"}
        with self.assertRaisesRegex(ValueError, "dependency_graph"):
            check_profile("heavy", ["Does the plan fit?"], heavy - {"dependency_graph"})
        with self.assertRaisesRegex(ValueError, "requires sensitivity"):
            check_profile("heavy", ["Does the plan fit?"], heavy)
        check_profile("heavy", ["Does the plan fit?"], heavy | {"sensitivity"})
        check_profile("heavy", ["Does the plan fit?"], heavy, sensitivity_reason="Time limits are indivisible and fixed.")

    def test_perspective_cap(self):
        with self.assertRaisesRegex(ValueError, "limit exceeded"):
            check_profile("light", ["Cost?", "Latency?", "Safety?"], BASE)


if __name__ == "__main__":
    unittest.main()
