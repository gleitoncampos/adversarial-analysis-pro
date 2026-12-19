"""Compare eligible options without assigning weights or imputing missing data."""
from math import isfinite


def compare_alternatives(options, criteria, constraints, *, baseline):
    """
    Return eligibility and undominated eligible options for stated directions.

    Criterion values must already be expressed in the same unit and horizon.
    A missing constraint or criterion remains unknown.
    """
    identifiers = [option["id"] for option in options]
    if baseline not in identifiers or len(set(identifiers)) != len(identifiers):
        raise ValueError("Expected one baseline and distinct option IDs")
    if not criteria or any(direction not in {"min", "max"} for direction in criteria.values()):
        raise ValueError("Expected explicit min or max criteria")
    groups = {"ineligible": [], "eligibility_unknown": [], "incomplete": [], "frontier": []}
    candidates = {}
    for option in options:
        name = option["id"]
        checks = [option["constraints"].get(key, "unknown") for key in constraints]
        if any(check not in {"pass", "fail", "unknown"} for check in checks):
            raise ValueError(f"Invalid constraint status for {name}")
        if "fail" in checks:
            groups["ineligible"].append(name)
        elif "unknown" in checks:
            groups["eligibility_unknown"].append(name)
        else:
            measured = [option["values"].get(key) for key in criteria]
            if any(value is None for value in measured):
                groups["incomplete"].append(name)
            elif any(type(value) not in (int, float) or not isfinite(value) for value in measured):
                raise ValueError(f"Expected finite comparable criteria for {name}")
            else:
                candidates[name] = tuple(
                    value if order == "max" else -value
                    for order, value in zip(criteria.values(), measured)
                )
    for name, values in candidates.items():
        dominated = any(
            all(other >= current for other, current in zip(competitor, values)) and competitor != values
            for competitor in candidates.values()
        )
        if not dominated:
            groups["frontier"].append(name)
    return groups
