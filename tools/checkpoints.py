"""Optional local checkpoint storage and conservative incremental review planning."""
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from .coverage_map import inventory_index

VERSION = 1
TOP_LEVEL = {"target_revision", "scope", "profile", "phase", "rounds_used", "meters", "units"}
UNIT_FIELDS = {"unit", "revision", "status", "dependencies"}
METER_FIELDS = {"provider", "unit", "remaining", "status"}


class CheckpointStore:
    """Store already-approved and masked metadata in an existing private directory."""

    def __init__(self, approved_directory):
        self.directory = Path(approved_directory).resolve(strict=True)
        if not self.directory.is_dir():
            raise ValueError("Checkpoint location must be a directory")

    def path(self, review_id):
        if re.fullmatch(r"[A-Za-z0-9_-]{1,64}", review_id) is None:
            raise ValueError("Invalid review ID")
        return self.directory / f"{review_id}.json"

    def save(self, review_id, metadata):
        destination = self.path(review_id)
        checkpoint = normalize(metadata)
        # Review-owned staging names let delete() remove files left by an interrupted save.
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=self.directory, prefix=f".{review_id}.", suffix=".tmp", delete=False
        ) as temporary:
            staged = Path(temporary.name)
            try:
                json.dump(checkpoint, temporary, indent=2, allow_nan=False)
                temporary.write("\n")
                temporary.flush()
                os.fsync(temporary.fileno())
                temporary.close()
                staged.replace(destination)
            finally:
                staged.unlink(missing_ok=True)

    def load(self, review_id):
        source = self.path(review_id)
        if source.is_symlink():
            raise ValueError("Checkpoint must be a regular file in approved storage")
        try:
            checkpoint = json.loads(source.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return None
        if checkpoint.get("checkpoint_version") != VERSION:
            raise ValueError("Unsupported checkpoint version")
        return normalize(checkpoint)

    def delete(self, review_id):
        self.path(review_id).unlink(missing_ok=True)
        for staged in self.directory.glob(f".{review_id}.*.tmp"):
            staged.unlink(missing_ok=True)


def project(record, fields):
    return {field: record[field] for field in sorted(fields)}


def normalize(metadata):
    checkpoint = project(metadata, TOP_LEVEL)
    checkpoint["checkpoint_version"] = VERSION
    checkpoint["units"] = [project(record, UNIT_FIELDS) for record in checkpoint["units"]]
    checkpoint["meters"] = [project(record, METER_FIELDS) for record in checkpoint["meters"]]
    for field in ("target_revision", "scope", "profile", "phase"):
        if not isinstance(checkpoint[field], str) or not checkpoint[field].strip():
            raise ValueError(f"Invalid checkpoint metadata field: {field}")
    if type(checkpoint["rounds_used"]) is not int or checkpoint["rounds_used"] < 0:
        raise ValueError("Invalid checkpoint round count")
    for record in checkpoint["units"]:
        if any(not isinstance(record[field], str) or not record[field].strip()
               for field in ("unit", "revision", "status")):
            raise ValueError("Units must use nonempty metadata strings")
        if not isinstance(record["dependencies"], list) or not all(
            isinstance(value, str) for value in record["dependencies"]
        ):
            raise ValueError("Dependencies must be a list of unit identifiers")
    inventory_index(checkpoint["units"])
    for meter in checkpoint["meters"]:
        if any(not isinstance(meter[field], str) or not meter[field].strip()
               for field in ("provider", "unit", "status")):
            raise ValueError("Budget meter metadata must use nonempty strings")
        amount = meter["remaining"]
        if amount is not None and type(amount) not in (int, float):
            raise ValueError("Budget meter remaining must be an amount or null")
    return checkpoint


def plan_resume(checkpoint, *, current_revision, current_scope, current_units):
    """Plan reuse without mixing revisions or reusing undisclosed accounting."""
    current = inventory_index(current_units)
    if checkpoint is None or checkpoint["scope"] != current_scope:
        return {
            "status": "checkpoint_unavailable" if checkpoint is None else "scope_changed",
            "reuse": [], "review": sorted(current), "revalidate": [], "rounds_used": None, "meters": None,
        }
    previous = inventory_index(checkpoint["units"])
    changed = set(previous) ^ set(current)
    for name in set(previous) & set(current):
        if (previous[name]["revision"], set(previous[name]["dependencies"])) != (
            current[name]["revision"], set(current[name]["dependencies"])
        ):
            changed.add(name)
    affected = changed.copy()
    while True:
        additions = {
            record["unit"] for record in current_units
            if affected.intersection(record["dependencies"])
        } - affected
        if not additions:
            break
        affected.update(additions)
    done = {name for name, record in previous.items() if record["status"] == "inspected"}
    usable = sorted((done & set(current)) - affected)
    same_revision = checkpoint["target_revision"] == current_revision
    return {
        "status": "resume" if same_revision else "new_revision",
        "reuse": usable if same_revision else [],
        "review": sorted(set(current) - set(usable)),
        "revalidate": [] if same_revision else usable,
        "rounds_used": checkpoint["rounds_used"],
        "meters": checkpoint["meters"],
    }
