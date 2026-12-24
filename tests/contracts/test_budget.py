from decimal import Decimal, localcontext
import unittest

from tools.budget import BudgetError, RunBudget, Usage

TOKENS = ("model-a", "tokens")
CALLS = ("model-a", "calls")
OTHER = ("model-b", "tokens")


class BudgetTests(unittest.TestCase):
    def test_strict_cap_rejects_unknown_before_admission(self):
        budget = RunBudget({TOKENS: 10})
        with self.assertRaisesRegex(BudgetError, "unknown upper bound"):
            budget.reserve("first", "verify", {TOKENS: None})
        budget.reserve("first", "verify", {TOKENS: 10})

    def test_caps_are_independent_across_units_and_providers(self):
        budget = RunBudget({TOKENS: 10, OTHER: 1, CALLS: 2})
        budget.reserve("first", "verify", {TOKENS: 9, OTHER: 1, CALLS: 2})
        budget.reserve("second", "gate", {TOKENS: 1, OTHER: 0, CALLS: 0})
        with self.assertRaisesRegex(BudgetError, "authorized cap exceeded"):
            budget.reserve("third", "gate", {TOKENS: 0, OTHER: 1, CALLS: 0})

    def test_phase_limit_and_measured_reconciliation(self):
        budget = RunBudget({TOKENS: 10}, phase_limits={"verify": {TOKENS: 6}})
        budget.reserve("first", "verify", {TOKENS: 6})
        budget.reconcile("first", {TOKENS: 2})
        with self.assertRaisesRegex(BudgetError, "authorized cap exceeded"):
            budget.reserve("second", "verify", {TOKENS: 5})
        budget.reserve("second", "gate", {TOKENS: 8})

    def test_unknown_and_estimated_usage_keep_reservation(self):
        for usage, estimated, expected in ((None, False, Usage(None, "unknown")), (1, True, Usage(Decimal(1), "estimated"))):
            with self.subTest(estimated=estimated):
                budget = RunBudget({TOKENS: 6})
                budget.reserve("first", "verify", {TOKENS: 6})
                self.assertEqual(budget.reconcile("first", {TOKENS: usage}, estimated=estimated)[TOKENS], expected)
                with self.assertRaisesRegex(BudgetError, "authorized cap exceeded"):
                    budget.reserve("next", "verify", {TOKENS: 1})

    def test_overrun_stops_new_operations(self):
        budget = RunBudget({TOKENS: 10})
        budget.reserve("first", "verify", {TOKENS: 3})
        self.assertEqual(budget.reconcile("first", {TOKENS: 4})[TOKENS], Usage(Decimal(4), "measured"))
        self.assertEqual(budget.incidents, (("first", TOKENS, Decimal(3), Decimal(4)),))
        with self.assertRaisesRegex(BudgetError, "incident"):
            budget.reserve("second", "verify", {TOKENS: 1})

    def test_rejects_invalid_operation_and_phase(self):
        with self.assertRaisesRegex(BudgetError, "unknown phase"):
            RunBudget({TOKENS: 10}, phase_limits={"verfy": {TOKENS: 1}})
        budget = RunBudget({TOKENS: 10}, phase_limits={"verify": {TOKENS: 1}})
        with self.assertRaisesRegex(BudgetError, "nonempty string"):
            budget.reserve("", "verify", {TOKENS: 1})
        with self.assertRaisesRegex(BudgetError, "unknown phase"):
            budget.reserve("first", "verfy", {TOKENS: 5})

    def test_cap_check_ignores_decimal_context_precision(self):
        with localcontext() as context:
            context.prec = 2
            budget = RunBudget({TOKENS: 10})
            budget.reserve("first", "verify", {TOKENS: 10})
            with self.assertRaisesRegex(BudgetError, "authorized cap exceeded"):
                budget.reserve("second", "verify", {TOKENS: "0.1"})

    def test_nested_calls_share_caps_and_require_permission(self):
        budget = RunBudget({TOKENS: 10}, max_depth=1)
        with self.assertRaisesRegex(BudgetError, "Nested"):
            budget.reserve("first", "verify", {TOKENS: 1}, depth=2)
        budget.reserve("first", "verify", {TOKENS: 7})
        with self.assertRaisesRegex(BudgetError, "authorized cap exceeded"):
            budget.reserve("child", "verify", {TOKENS: 4}, depth=1)


if __name__ == "__main__":
    unittest.main()
