"""Plan a risk-led review from an explicit inventory of target units."""


def inventory_index(units):
    index = {unit["unit"]: unit for unit in units}
    if len(index) != len(units):
        raise ValueError("Duplicate coverage unit")
    for unit in units:
        for dependency in unit["dependencies"]:
            if dependency not in index:
                raise ValueError(f'{unit["unit"]}: unknown dependency {dependency}')
    return index


def inspection_plan(units):
    """Return pending critical units and their transitive dependencies once."""
    index = inventory_index(units)
    pending = [unit["unit"] for unit in reversed(units) if unit["criticality"] == "critical" and unit["in_scope"]]
    seen = set()
    plan = []
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        entry = index[name]
        if entry["status"] != "inspected":
            plan.append(name)
        pending.extend(reversed(entry["dependencies"]))
    return plan


def coverage_gaps(units):
    """Return incomplete in-scope units, including out-of-scope dependencies."""
    index = inventory_index(units)
    pending = [unit["unit"] for unit in units if unit["in_scope"]]
    seen = set()
    gaps = []
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        seen.add(name)
        entry = index[name]
        if entry["status"] != "inspected":
            gaps.append(name)
        pending.extend(entry["dependencies"])
    return sorted(gaps)
