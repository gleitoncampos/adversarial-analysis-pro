"""Identity helpers for evaluation case definitions."""
from hashlib import sha256
import json


def case_definition_digest(case):
    canonical = json.dumps(case, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256(canonical.encode("utf-8")).hexdigest()
