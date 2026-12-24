"""Summarize human adjudications joined to structured evaluation runs."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from statistics import mean

KEY = ("case_id", "model", "arm", "repetition", "split")
DIMENSIONS = ("severity", "confidence", "traceability", "coverage")


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def runs_key(row):
    return tuple(row[name] for name in KEY)


def summarize(rows, reviews):
    if len({runs_key(row) for row in rows}) != len(rows):
        raise ValueError("Run keys must be unique")
    by_run = {runs_key(review): review for review in reviews}
    if len(by_run) != len(reviews) or not by_run.keys() <= {runs_key(row) for row in rows}:
        raise ValueError("Reviews must name distinct existing runs")
    groups = defaultdict(list)
    for row in rows:
        groups[row["split"], row["model"], row["arm"]].append(row)
    return [
        dict(split=split, model=model, arm=arm, **summarize_group(group, by_run))
        for (split, model, arm), group in sorted(groups.items())
    ]


def summarize_group(rows, reviews):
    completed = [row for row in rows if row["status"] == "completed"]
    scored = [(row, reviews[runs_key(row)]) for row in completed if runs_key(row) in reviews]
    totals = Counter()
    observed_tokens = []
    observed_costs = defaultdict(list)
    def counts(review, field):
        count = review[field]
        if type(count) is not int or count < 0:
            raise ValueError(f"Expected nonnegative review count: {field}")
        return count
    verdicts_by_case = defaultdict(list)
    for row, review in scored:
        for field in ("true_positives", "false_positives", "false_negatives"):
            totals[field] += counts(review, field)
        totals["correct_verdict"] += int(review["verdict_correct"] is True)
        verdicts_by_case[row["case_id"]].append(review["observed_verdict"])
        for dimension in DIMENSIONS:
            passed, checked = review[dimension]
            if type(passed) is not int or type(checked) is not int or not 0 <= passed <= checked:
                raise ValueError(f"Invalid score pair: {dimension}")
            totals[dimension] += passed
            totals[f"{dimension}_checks"] += checked
        tokens = (row.get("token_usage") or {}).get("totalTokens")
        if type(tokens) is int and tokens > 0:
            observed_tokens.append((tokens, review["true_positives"]))
    for row in rows:
        cost = row.get("measured_cost")
        if cost:
            observed_costs[cost["provider"], cost["unit"]].append(cost["amount"])
    verdict_pairs = [left == right for values in verdicts_by_case.values() for left, right in combinations(values, 2)]
    true_positives = totals["true_positives"]
    return dict(
        attempted=len(rows),
        failed=len(rows) - len(completed),
        scored=len(scored),
        unscored=len(completed) - len(scored),
        correct_verdict_rate=ratio(totals["correct_verdict"], len(scored)),
        precision=ratio(true_positives, true_positives + totals["false_positives"]),
        recall=ratio(true_positives, true_positives + totals["false_negatives"]),
        false_positives=totals["false_positives"],
        scores={dimension: ratio(totals[dimension], totals[f"{dimension}_checks"]) for dimension in DIMENSIONS},
        verdict_consistency=ratio(sum(verdict_pairs), len(verdict_pairs)),
        successful_latency_mean=mean(row["elapsed_seconds"] for row in completed) if completed else None,
        token_rows=len(observed_tokens),
        valid_findings_per_1000_tokens=ratio(1000 * sum(hits for _, hits in observed_tokens),
                                             sum(tokens for tokens, _ in observed_tokens)),
        measured_cost=[dict(provider=provider, unit=unit, rows=len(values), total=sum(values))
                       for (provider, unit), values in sorted(observed_costs.items())],
    )


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs")
    parser.add_argument("adjudications")
    args = parser.parse_args()
    print(json.dumps(summarize(read_jsonl(args.runs), read_jsonl(args.adjudications)), indent=2))


if __name__ == "__main__":
    main()
