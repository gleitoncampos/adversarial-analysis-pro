"""Validate and count the exact workload before a benchmark starts."""
from .records import case_definition_digest

SPLITS = ("calibration", "evaluation")


def validate_corpus(cases):
    seen = set()
    groups = {}
    artifacts = {}
    for case in cases:
        identifier = case.get("id")
        if not isinstance(identifier, str) or not identifier.strip() or identifier in seen:
            raise ValueError("Case IDs must be nonempty and unique")
        seen.add(identifier)
        split = case.get("split")
        if split not in SPLITS:
            raise ValueError(f"{identifier}: unknown corpus split")
        for field in ("artifact", "family"):
            text = case.get(field)
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"{identifier}: {field} is missing")
        expected = case.get("expected")
        if not isinstance(expected, dict) or not isinstance(expected.get("verdict"), str):
            raise ValueError(f"{identifier}: expected verdict is missing")
        for field in ("findings", "anchors"):
            entries = expected.get(field)
            if not isinstance(entries, list) or any(not isinstance(item, str) or not item.strip() for item in entries):
                raise ValueError(f"{identifier}: expected {field} must contain text entries")
        group = case.get("source_group", identifier)
        if not isinstance(group, str) or not group.strip():
            raise ValueError(f"{identifier}: source_group must be a nonempty string")
        if groups.setdefault(group, split) != split:
            raise ValueError(f"{identifier}: source group crosses corpus splits")
        normalized = " ".join(case["artifact"].casefold().split())
        if artifacts.setdefault(normalized, split) != split:
            raise ValueError(f"{identifier}: duplicate artifact crosses corpus splits")


def select_cases(cases, split, identifiers=None):
    validate_corpus(cases)
    requested = set(identifiers or ())
    if identifiers and len(identifiers) != len(requested):
        raise ValueError("Case selection contains duplicate IDs")
    selected = [
        case for case in cases
        if case["split"] == split and (not requested or case["id"] in requested)
    ]
    if not selected or (requested and {case["id"] for case in selected} != requested):
        raise ValueError("Case selection does not match the chosen split")
    return selected


def plan_workload(cases, models, arms, repetitions, max_attempts=None, *, timeout_seconds, token_ceiling=None,
                  effort=None):
    for values, label in ((models, "models"), (arms, "arms")):
        if not values or any(not value.strip() for value in values) or len(values) != len(set(values)):
            raise ValueError(f"Benchmark {label} must be nonempty and unique")
    if repetitions < 1 or timeout_seconds < 1:
        raise ValueError("Repetitions and timeout must be positive")
    if token_ceiling is not None and token_ceiling < 1:
        raise ValueError("The token ceiling must be a positive integer")
    if effort is not None and not effort.strip():
        raise ValueError("The reasoning effort must be nonempty")
    attempts = len(cases) * len(models) * len(arms) * repetitions
    if max_attempts is not None and max_attempts < 1:
        raise ValueError("The attempt cap must be a positive integer")
    if max_attempts is not None and attempts > max_attempts:
        raise ValueError(f"Planned attempts ({attempts}) exceed the authorized attempt cap ({max_attempts})")
    return {
        "cases": [{"id": case["id"], "sha256": case_definition_digest(case)} for case in cases],
        "models": list(models), "arms": list(arms), "repetitions": repetitions,
        "planned_attempts": attempts, "max_attempts": max_attempts, "timeout_seconds": timeout_seconds,
        "token_ceiling": token_ceiling, "effort": effort,
    }
