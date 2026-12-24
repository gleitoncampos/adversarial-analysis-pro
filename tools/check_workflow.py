"""Check the phase trace of an analysis run."""
from dataclasses import dataclass

ROUND_LIMITS = {"light": 1, "default": 2, "heavy": 3}
NEXT_PHASE = {
    "scope": "decompose",
    "decompose": "contest",
    "contest": "verify",
    "verify": "arbitrate",
    "arbitrate": "gate",
    "gate": "contest",
}
STOP_STATUSES = {"complete", "partial", "blocked"}
ADVERSE_VERDICTS = {"contradicted_or_infeasible", "materially_compromised"}
VERDICTS = ADVERSE_VERDICTS | {"robust_within_scope", "viable_with_conditions", "inconclusive"}


@dataclass(frozen=True)
class RunOutcome:
    status: str
    verdict: str | None = None
    reason: str | None = None
    confirmed_hard_violation: bool = False


def check_trace(phases, profile, outcome, *, authorized_rounds=None, previous_rounds=0, interrupted_round=False):
    """Return total rounds consumed or raise ValueError for an invalid trace."""
    if not phases or phases[0] != "scope" or phases[-1] != "conclude":
        raise ValueError("Trace must start at scope and end at conclude")
    if outcome.status not in STOP_STATUSES:
        raise ValueError("Trace must have a terminal execution status")
    if outcome.status != "complete" and not (outcome.reason or "").strip():
        raise ValueError("Partial or blocked status requires a reason")
    if outcome.status == "complete" and outcome.verdict not in VERDICTS:
        raise ValueError("Complete status requires a recognized verdict")
    if outcome.confirmed_hard_violation and (
        outcome.status == "blocked" or outcome.verdict != "contradicted_or_infeasible"
    ):
        raise ValueError("A confirmed hard violation requires a recorded adverse verdict")
    limit = ROUND_LIMITS.get(profile)
    if limit is None:
        raise ValueError(f"Unknown profile: {profile}")
    if authorized_rounds is not None:
        if type(authorized_rounds) is not int or authorized_rounds < 0:
            raise ValueError("Authorized rounds must be a nonnegative integer")
        limit = min(limit, authorized_rounds)
    if type(previous_rounds) is not int or not 0 <= previous_rounds <= limit:
        raise ValueError("Previous rounds must be a nonnegative integer within the limit")
    if type(interrupted_round) is not bool:
        raise ValueError("Interrupted round must be a boolean")
    for current, following in zip(phases, phases[1:]):
        if following == "conclude":
            allowed = current in NEXT_PHASE and (current == "gate" or outcome.status != "complete")
        else:
            allowed = NEXT_PHASE.get(current) == following
        if not allowed:
            raise ValueError(f"Invalid transition: {current} -> {following}")
    contests = phases.count("contest")
    # The first replayed contest is the interrupted round; it stays charged even if the run stops earlier.
    rounds = previous_rounds + (max(contests, 1) if interrupted_round else contests)
    if rounds > limit:
        raise ValueError(f"Round limit exceeded: {rounds} > {limit}")
    return rounds
