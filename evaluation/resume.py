"""Verify previous attempts before resuming into a new result file."""
import json
from pathlib import Path


def read_previous_attempts(path, schedule, *, plan_id, host):
    """Read a completed prefix of the exact schedule and its batch ID."""
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]
    if not rows or len(rows) > len(schedule):
        raise ValueError("Resume input must contain a nonempty prefix of the plan")
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError("Resume input must contain JSON attempt records")
    batch_id = rows[0].get("batch_id")
    if not isinstance(batch_id, str) or not batch_id:
        raise ValueError("Resume input has no batch ID")
    seen = set()
    for ordinal, (row, planned) in enumerate(zip(rows, schedule), start=1):
        identity = {field: row.get(field) for field in planned}
        if row.get("plan_id") != plan_id or row.get("host") != host:
            raise ValueError(f"Attempt {ordinal}: previous result has a different plan or host")
        if row.get("batch_id") != batch_id or row.get("planned_attempts") != len(schedule):
            raise ValueError(f"Attempt {ordinal}: batch or workload metadata is inconsistent")
        if row.get("ordinal") != ordinal or identity != planned:
            raise ValueError(f"Attempt {ordinal}: results must match the beginning of the schedule in order")
        run_id = row.get("run_id")
        if not isinstance(run_id, str) or not run_id or run_id in seen:
            raise ValueError(f"Attempt {ordinal}: missing or repeated run identity")
        if row.get("status") not in {"completed", "failed", "budget_exceeded"}:
            raise ValueError(f"Attempt {ordinal}: previous result has unknown execution status")
        seen.add(run_id)
    return rows, batch_id
