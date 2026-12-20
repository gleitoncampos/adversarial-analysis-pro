"""Create a blinded review packet and map adjudications back to run records."""
import argparse
import json
from pathlib import Path
from random import SystemRandom

from .records import case_definition_digest
from .score import KEY, read_jsonl, runs_key


def review_packet(runs, cases, *, shuffle=None):
    by_case = {case["id"]: case for case in cases}
    if len(by_case) != len(cases) or len({runs_key(row) for row in runs}) != len(runs):
        raise ValueError("Case and run identifiers must be unique")
    completed = [row for row in runs if row["status"] == "completed"]
    (shuffle or SystemRandom().shuffle)(completed)
    packet, mapping = [], []
    for index, row in enumerate(completed, start=1):
        review_id = f"review-{index:04d}"
        case = by_case[row["case_id"]]
        expected_digest = row.get("case_definition_sha256")
        if expected_digest is not None and case_definition_digest(case) != expected_digest:
            raise ValueError(f'Case definition changed after run: {row["case_id"]}')
        packet.append(dict(review_id=review_id, artifact=case["artifact"], expected=case["expected"], answer=row["answer"]))
        address = {"run_id": row["run_id"]} if "run_id" in row else {field: row[field] for field in KEY}
        mapping.append(dict(review_id=review_id, **address))
    return packet, mapping


def map_reviews(reviews, mapping):
    by_id = {entry["review_id"]: entry for entry in mapping}
    if len(by_id) != len(mapping) or len({row["review_id"] for row in reviews}) != len(reviews):
        raise ValueError("Mapping and review IDs must be unique")
    result = []
    for review in reviews:
        identifier = review["review_id"]
        if identifier not in by_id:
            raise ValueError(f"Unknown review ID: {identifier}")
        address = by_id[identifier]
        result.append({**review, **address})
    return result


def write_jsonl(path, rows):
    with Path(path).open("x", encoding="utf-8") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="mode", required=True)
    prepare = subparsers.add_parser("prepare")
    for name in ("runs", "cases", "packet", "key"):
        prepare.add_argument(name, type=Path)
    unblind = subparsers.add_parser("unblind")
    for name in ("reviews", "key", "output"):
        unblind.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.mode == "prepare":
        if args.packet.resolve() == args.key.resolve() or args.packet.exists() or args.key.exists():
            parser.error("Use distinct new files for the packet and key")
        cases = json.loads(args.cases.read_text(encoding="utf-8"))
        packet, key = review_packet(read_jsonl(args.runs), cases)
        write_jsonl(args.packet, packet)
        write_jsonl(args.key, key)
    else:
        write_jsonl(args.output, map_reviews(read_jsonl(args.reviews), read_jsonl(args.key)))


if __name__ == "__main__":
    main()
