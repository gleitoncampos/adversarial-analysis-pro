"""Apply the verdict table to conclusions already reviewed for evidence."""


def decide_verdict(
    *,
    confirmed_hard_violation=False,
    pivotal_claim_refuted=False,
    material_compromise=False,
    material_gap=False,
    supported_conditions=False,
):
    if confirmed_hard_violation or pivotal_claim_refuted:
        return "contradicted_or_infeasible"
    if material_compromise:
        return "materially_compromised"
    if material_gap:
        return "inconclusive"
    if supported_conditions:
        return "viable_with_conditions"
    return "robust_within_scope"
