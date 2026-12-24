"""Validate an analysis document with the optional jsonschema dependency."""
import argparse
import json
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

if __package__:
    from .argument_graph import check_graph
    from .check_workflow import ROUND_LIMITS, STOP_STATUSES
    from .coverage_map import coverage_gaps
else:
    from argument_graph import check_graph
    from check_workflow import ROUND_LIMITS, STOP_STATUSES
    from coverage_map import coverage_gaps

SCHEMA = Path(__file__).resolve().parents[1] / "schemas" / "analysis-v1.schema.json"
NODE_COLLECTIONS = {"C": "claims", "A": "assumptions", "E": "evidence", "H": "hypotheses", "O": "objections"}


def index_ids(records, field="id"):
    values = set()
    for record in records:
        identifier = record[field]
        if identifier in values:
            raise ValueError(f"Duplicate {field}: {identifier}")
        values.add(identifier)
    return values


def require_ids(ids, available, context):
    for identifier in ids:
        if identifier not in available:
            raise ValueError(f"{context}: unresolved reference {identifier}")


def check_references(document):
    evidence = index_ids(document["evidence"])
    gaps = coverage_gaps(document["coverage"])
    verdict = document["verdict"]
    if gaps and verdict and verdict["outcome"] == "robust_within_scope":
        raise ValueError(f"Robust verdict with incomplete in-scope coverage: {', '.join(gaps)}")
    if document["verdict"] is not None:
        require_ids(document["verdict"]["evidence_ids"], evidence, "verdict")
    collections = (
        ("findings",) if document["kind"] == "report"
        else ("claims", "assumptions", "hypotheses", "objections", "arbitration")
    )
    for name in collections:
        field = "objection_id" if name == "arbitration" else "id"
        index_ids(document[name], field)
        for record in document[name]:
            require_ids(record["evidence_ids"], evidence, record[field])

    if document["kind"] == "ledger":
        status = document["state"]["status"]
        numbers = [record["number"] for record in document["rounds"]]
        if numbers != list(range(1, len(numbers) + 1)):
            raise ValueError("Round numbers must be consecutive and start at 1")
        if status == "pending" and numbers:
            raise ValueError("A pending ledger cannot have consumed rounds")
        if len(numbers) > ROUND_LIMITS[document["profile"]]:
            raise ValueError("Ledger exceeds the profile round limit")
        objections = index_ids(document["objections"])
        verified_evidence = {entry["id"] for entry in document["evidence"] if entry["status"] == "verified"}
        for record in document["arbitration"]:
            identifier = record["objection_id"]
            require_ids([identifier], objections, "arbitration")
            if record["independent_review"] and document["runtime"] != "multiagent":
                raise ValueError(f"{identifier}: independent review requires Multiagent runtime")
            if record["disposition"] == "accepted" and not verified_evidence.intersection(record["evidence_ids"]):
                raise ValueError(f"{identifier}: accepted disposition needs verified evidence")
            duplicate = record["duplicate_of"]
            if record["disposition"] == "duplicate":
                if duplicate is None or duplicate == identifier:
                    raise ValueError(f"{identifier}: expected a distinct duplicate_of")
                require_ids([duplicate], objections, identifier)
            elif duplicate is not None:
                raise ValueError(f"{identifier}: duplicate_of requires duplicate disposition")
        accepted = {record["objection_id"] for record in document["arbitration"] if record["disposition"] == "accepted"}
        hard_violations = [
            record["id"] for record in document["objections"]
            if record["hard_constraint_violation"] and record["id"] in accepted
        ]
        unproven = [
            record["id"] for record in document["objections"]
            if record["id"] in hard_violations
            and record["kind"] in {"unverified_allegation", "plausible_risk"}
        ]
        if unproven:
            raise ValueError(f"Hard constraint violation requires a proven objection kind: {unproven}")
        verdict = document["verdict"]
        if hard_violations and status == "blocked":
            raise ValueError("Confirmed hard constraint violation is a scoped finding; use partial, not blocked")
        if hard_violations and (
            verdict["outcome"] != "contradicted_or_infeasible" if verdict is not None
            else document["state"]["phase"] == "conclude" or status in STOP_STATUSES
        ):
            raise ValueError("Confirmed hard constraint violation requires a contradicted_or_infeasible verdict")
        duplicates = {record["objection_id"]: record["duplicate_of"] for record in document["arbitration"]}
        for identifier in duplicates:
            seen = set()
            while identifier is not None:
                if identifier in seen:
                    raise ValueError(f"{identifier}: duplicate_of chain does not reach an original")
                seen.add(identifier)
                identifier = duplicates.get(identifier)
        nodes = index_ids(document["graph"]["nodes"])
        for node in nodes:
            if node[0] != "G":
                require_ids([node], index_ids(document[NODE_COLLECTIONS[node[0]]]), "graph node")
        for edge in document["graph"]["edges"]:
            require_ids([edge["source"], edge["target"]], nodes, "graph edge")
        check_graph(document["graph"])


def validate(document):
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    if isinstance(document, dict) and isinstance(document.get("kind"), str) and document["kind"] in {"ledger", "report"}:
        # Select the branch to report the failing field instead of a generic oneOf error.
        schema["$ref"] = f"#/$defs/{document['kind']}"
        del schema["oneOf"]
    Draft202012Validator(schema).validate(document)
    check_references(document)


def reject_constant(name):
    raise ValueError(f"Non-JSON numeric constant: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", type=Path)
    args = parser.parse_args()
    try:
        validate(json.loads(args.document.read_text(encoding="utf-8"), parse_constant=reject_constant))
    except ValidationError as error:
        path = ".".join(str(part) for part in error.absolute_path) or "$"
        parser.exit(1, f"{path}: {error.message}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Valid: {args.document}")


if __name__ == "__main__":
    main()
