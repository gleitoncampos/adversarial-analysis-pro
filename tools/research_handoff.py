"""Prepare a bounded research envelope and normalize returned evidence."""
from copy import deepcopy


def prepare_request(*, available, authorized_native, depth, request):
    if not available or type(depth) is not int or depth < 1:
        fallback = "native" if authorized_native else "evidence_gap"
        return {"mode": fallback, "reason": "Research capability or authorized call depth unavailable"}
    required = ("request_id", "target_revision", "question", "scope", "claims", "falsifiers", "existing_evidence_ids", "budget",
                "permitted_inputs", "permitted_destinations")
    if any(key not in request for key in required):
        raise ValueError("Incomplete research request")
    if not all(isinstance(request[key], list) for key in ("permitted_inputs", "permitted_destinations")):
        raise ValueError("Permitted inputs and destinations must be lists")
    # Construct the outbound envelope from approved keys rather than copying ambient context.
    envelope = {key: deepcopy(request[key]) for key in required}
    envelope["remaining_depth"] = 0
    return {"mode": "delegate", "request": envelope}


def import_response(request, response, existing_evidence):
    if any(response.get(key) != request[key] for key in ("request_id", "target_revision")):
        raise ValueError("Response does not match the open research request")
    status = response.get("status")
    if status not in {"complete", "partial", "blocked"}:
        raise ValueError("Invalid research completion status")
    if not all(isinstance(response.get(key), list) for key in ("gaps", "usage", "evidence")):
        raise ValueError("Research response must declare gaps, usage and evidence")
    if not all(isinstance(gap, str) and gap.strip() for gap in response["gaps"]):
        raise ValueError("Research gaps must be nonblank reasons")
    if status != "complete" and not response["gaps"]:
        raise ValueError("Incomplete research must declare its gaps")
    records = deepcopy(existing_evidence)
    by_origin = {(item["source"], item["locator"], item["observation"]): item["id"] for item in records}
    next_id = max((int(item["id"][1:]) for item in records), default=0) + 1
    mapping = {}
    remote_status = {}
    for item in response["evidence"]:
        remote_id = item["id"]
        if remote_id in mapping:
            raise ValueError(f"Duplicate remote evidence ID: {remote_id}")
        origin = item["source"], item["locator"], item["observation"]
        if not all(isinstance(value, str) and value.strip() for value in origin):
            raise ValueError("Returned evidence needs an original source, locator and observation")
        if item.get("status") not in {"verified", "unverified", "unavailable"}:
            raise ValueError(f"Returned evidence needs a verification status: {remote_id}")
        remote_status[remote_id] = item["status"]
        if origin not in by_origin:
            by_origin[origin] = f"E{next_id}"
            next_id += 1
            records.append(
                dict(id=by_origin[origin], source=origin[0], locator=origin[1],
                     observation=origin[2], status="unverified")
            )
        mapping[remote_id] = by_origin[origin]
    return {
        "status": status, "evidence": records, "id_mapping": mapping, "remote_status": remote_status,
        "gaps": deepcopy(response["gaps"]), "usage": deepcopy(response["usage"]),
    }
