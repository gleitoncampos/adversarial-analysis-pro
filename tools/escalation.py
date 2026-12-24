"""Choose whether to continue an already scoped review."""
DEPTH = {"light": 0, "default": 1, "heavy": 2}


def escalation_action(
    policy,
    profile,
    candidate,
    *,
    material_gap,
    can_resolve,
    authorized_resources,
    isolation_available=True,
    useful_findings=True,
    ceiling=None,
):
    """Return continue, complete, partial or blocked for the declared facts."""
    if policy not in {"manual", "adaptive", "autonomous"}:
        raise ValueError(f"Unknown policy: {policy}")
    if profile not in DEPTH or candidate not in DEPTH or (ceiling is not None and ceiling not in DEPTH):
        raise ValueError("Unknown profile or authorized ceiling")
    if not isolation_available:
        return "partial" if useful_findings else "blocked"
    if not material_gap:
        return "complete"
    if not (can_resolve and authorized_resources):
        return "partial" if useful_findings else "blocked"
    if DEPTH[candidate] <= DEPTH[profile]:
        return "continue"
    if policy == "autonomous" and ceiling is not None and DEPTH[candidate] <= DEPTH[ceiling]:
        return "continue"
    return "partial" if useful_findings else "blocked"
