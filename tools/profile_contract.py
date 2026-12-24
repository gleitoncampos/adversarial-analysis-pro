"""Validate declared profile deliverables and detect exact duplicate questions."""

BASE = frozenset({"verdict", "strongest_case", "pivotal_premise", "checked_objections", "material_gaps"})
DEFAULT = BASE | {"ledger", "adjudication", "material_dimensions"}
REQUIRED = {
    "light": BASE,
    "default": DEFAULT,
    "heavy": DEFAULT | {"coverage_map", "dependency_graph"},
}
MAX_PERSPECTIVES = {"light": 2, "default": 5, "heavy": 8}


def check_profile(profile, questions, deliverables, *, modules=(), relevant_modules=(), sensitivity_reason=None):
    if profile not in REQUIRED:
        raise ValueError(f"Unknown profile: {profile}")
    normalized = [" ".join(question.casefold().split()).rstrip("?. ") for question in questions]
    if not normalized or not all(normalized):
        raise ValueError("At least one distinct decision question is required")
    if len(set(normalized)) != len(normalized):
        raise ValueError("Duplicate perspective question")
    if len(normalized) > MAX_PERSPECTIVES[profile]:
        raise ValueError("Perspective limit exceeded")
    provided = set(deliverables)
    missing = REQUIRED[profile] - provided
    if missing:
        raise ValueError(f"Missing deliverables: {', '.join(sorted(missing))}")
    if profile == "heavy" and "sensitivity" not in provided and not (sensitivity_reason or "").strip():
        raise ValueError("Heavy requires sensitivity or a reason why it is inapplicable")
    irrelevant = set(modules) - set(relevant_modules)
    if irrelevant:
        raise ValueError(f"Loaded irrelevant modules: {', '.join(sorted(irrelevant))}")
