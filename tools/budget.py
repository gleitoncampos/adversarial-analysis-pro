"""Optional reserve and reconcile checks for a single authorized run."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from fractions import Fraction

PHASES = frozenset({"scope", "decompose", "contest", "verify", "arbitrate", "gate", "conclude"})


class BudgetError(ValueError):
    """An operation cannot be admitted under the current budget."""


@dataclass(frozen=True)
class Usage:
    amount: Decimal | None
    status: str


def amounts(values, *, unknown_ok=False):
    result = {}
    for key, value in values.items():
        if value is None and unknown_ok:
            result[key] = None
            continue
        try:
            amount = Decimal(str(value))
        except InvalidOperation as error:
            raise BudgetError(f"{key}: expected a finite nonnegative amount") from error
        if not amount.is_finite() or amount < 0:
            raise BudgetError(f"{key}: expected a finite nonnegative amount")
        result[key] = amount
    return result


class RunBudget:
    """Track independent (provider, unit) meters and optional phase ceilings."""

    def __init__(self, limits, *, phase_limits=None, max_depth=0):
        if type(max_depth) is not int or max_depth < 0:
            raise BudgetError("max_depth must be a nonnegative integer")
        unknown = set(phase_limits or {}) - PHASES
        if unknown:
            raise BudgetError(f"unknown phase: {sorted(unknown)}")
        self._limits = amounts(limits)
        self._phase_limits = {
            phase: amounts(values) for phase, values in (phase_limits or {}).items()
        }
        self._max_depth = max_depth
        self._pending = {}
        self._settled = {}
        self._incidents = []

    @property
    def incidents(self):
        return tuple(self._incidents)

    def _committed(self, key, phase=None):
        total = Fraction(0)
        for collection in (self._pending, self._settled):
            for operation_phase, charges in collection.values():
                if phase is None or phase == operation_phase:
                    total += Fraction(charges.get(key) or 0)
        return total

    def reserve(self, operation, phase, bounds, *, depth=0):
        """Admit an operation atomically or leave all reservations unchanged."""
        if not isinstance(operation, str) or not operation:
            raise BudgetError("operation must be a nonempty string")
        if phase not in PHASES:
            raise BudgetError(f"unknown phase: {phase}")
        if self._incidents:
            raise BudgetError("Review the budget incident before attempting further operations")
        if operation in self._pending or operation in self._settled:
            raise BudgetError(f"Duplicate operation: {operation}")
        if type(depth) is not int or not 0 <= depth <= self._max_depth:
            raise BudgetError("Nested call exceeds authorized depth")
        bounds = amounts(bounds, unknown_ok=True)
        for applicable_phase, caps in ((None, self._limits), (phase, self._phase_limits.get(phase, {}))):
            for key, cap in caps.items():
                bound = bounds.get(key)
                if bound is None:
                    raise BudgetError(f"{key}: unknown upper bound under strict cap")
                if self._committed(key, applicable_phase) + Fraction(bound) > Fraction(cap):
                    raise BudgetError(f"{key}: authorized cap exceeded")
        self._pending[operation] = (phase, bounds)

    def reconcile(self, operation, actual, *, estimated=False):
        """Replace measured holds; retain the full hold for unknown or estimated use."""
        if operation not in self._pending:
            raise BudgetError(f"No pending reservation: {operation}")
        actual = amounts(actual, unknown_ok=True)
        phase, bounds = self._pending[operation]
        charges = {}
        usage = {}
        for key in bounds.keys() | actual.keys():
            bound, amount = bounds.get(key), actual.get(key)
            if amount is None:
                charges[key] = bound
                usage[key] = Usage(None, "unknown")
                continue
            if bound is not None and amount > bound:
                self._incidents.append((operation, key, bound, amount))
            if key not in bounds and (
                key in self._limits or key in self._phase_limits.get(phase, {})
            ):
                self._incidents.append((operation, key, None, amount))
            charges[key] = max(bound, amount) if estimated and bound is not None else amount
            usage[key] = Usage(amount, "estimated" if estimated else "measured")
        self._settled[operation] = (phase, charges)
        del self._pending[operation]
        return usage
