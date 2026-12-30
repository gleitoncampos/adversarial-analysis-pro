"""Summarize human adjudications joined to structured evaluation runs."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path
from statistics import mean

KEY = ("case_id", "model", "arm", "repetition", "split")
GROUP = ("split", "model", "selected_model", "host", "runtime", "arm", "skill_revision", "token_ceiling", "effort")
PAIR = ("batch_id", "split", "case_id", "case_definition_sha256", "model", "selected_model", "host", "runtime", "repetition")
BUDGET = ("token_ceiling", "effort")
DIMENSIONS = ("severity", "confidence", "traceability", "coverage")


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def runs_key(row):
    if "run_id" in row:
        return (row["run_id"],)
    return tuple(row[name] for name in KEY)


def review_index(rows, reviews):
    keys = {runs_key(row) for row in rows}
    if len(keys) != len(rows):
        raise ValueError("Run keys must be unique")
    by_run = {runs_key(review): review for review in reviews}
    if len(by_run) != len(reviews) or not by_run.keys() <= keys:
        raise ValueError("Reviews must name distinct existing runs")
    return by_run


def summarize(rows, reviews):
    by_run = review_index(rows, reviews)
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row.get(field) for field in GROUP)].append(row)
    return [
        dict(zip(GROUP, group_key), **summarize_group(group, by_run))
        for group_key, group in sorted(groups.items(), key=lambda item: repr(item[0]))
    ]


def pair_key(row):
    """Pairing fields, or None for legacy rows; arms pair only under the same budget."""
    pair = tuple(row.get(field) for field in PAIR)
    return None if None in pair else pair + tuple(row.get(field) for field in BUDGET)


def paired_comparison(rows, reviews, *, comparator="comparison"):
    """Compare reviewed pairs from the same batch, case, observed host and budget."""
    by_run = review_index(rows, reviews)
    indexed = defaultdict(list)
    for row in rows:
        pair = pair_key(row)
        if pair is not None:
            indexed[pair, row["arm"]].append(row)
    groups = defaultdict(list)
    unmatched = defaultdict(int)
    candidates = set()
    for row in rows:
        if row["arm"] in {"baseline", "comparison"}:
            continue
        group = tuple(row.get(field) for field in GROUP)
        pair = pair_key(row)
        matches = indexed[pair, comparator]
        if len(matches) > 1:
            raise ValueError("Ambiguous comparator rows for a pairing key")
        if matches and (group, pair) in candidates:
            raise ValueError("Ambiguous candidate rows for a pairing key")
        candidates.add((group, pair))
        if not matches or row["status"] != "completed" or runs_key(row) not in by_run:
            unmatched[group] += 1
            continue
        control = matches[0]
        if control["status"] != "completed" or runs_key(control) not in by_run:
            unmatched[group] += 1
            continue
        groups[group].append((row, control))
    results = []
    for group in sorted(groups.keys() | unmatched.keys(), key=repr):
        pairs = groups[group]
        candidate = summarize_group([row for row, _ in pairs], by_run)
        reference = summarize_group([row for _, row in pairs], by_run)
        results.append(dict(zip(GROUP, group), comparator=comparator,
                            matched=len(pairs), unmatched=unmatched[group],
                            candidate=candidate, reference=reference,
                            comparison_basis="observational"))
    return results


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
    strata = {"family": defaultdict(Counter), "repetition": defaultdict(Counter)}
    for row, review in scored:
        for field in ("true_positives", "false_positives", "false_negatives"):
            totals[field] += counts(review, field)
        if type(review["verdict_correct"]) is not bool:
            raise ValueError("verdict_correct must be a boolean")
        totals["correct_verdict"] += int(review["verdict_correct"])
        for field, stratum in strata.items():
            counter = stratum[row.get(field)]
            counter["scored"] += 1
            counter["correct_verdict"] += int(review["verdict_correct"])
            for count in ("true_positives", "false_positives", "false_negatives"):
                counter[count] += review[count]
        verdicts_by_case[row["case_id"]].append(review["observed_verdict"])
        for dimension in DIMENSIONS:
            passed, checked = review[dimension]
            if type(passed) is not int or type(checked) is not int or not 0 <= passed <= checked:
                raise ValueError(f"Invalid score pair: {dimension}")
            totals[dimension] += passed
            totals[f"{dimension}_checks"] += checked
        tokens = (row.get("token_usage") or {}).get("totalTokens")
        if type(tokens) is int:
            tokens += sum(usage["totalTokens"] for usage in (row.get("agent_token_usage") or {}).values())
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
        budget_exceeded=sum(row["status"] == "budget_exceeded" for row in rows),
        scored=len(scored),
        unscored=len(completed) - len(scored),
        correct_verdict_rate=ratio(totals["correct_verdict"], len(scored)),
        precision=ratio(true_positives, true_positives + totals["false_positives"]),
        recall=ratio(true_positives, true_positives + totals["false_negatives"]),
        false_positives=totals["false_positives"],
        false_positives_per_scored=ratio(totals["false_positives"], len(scored)),
        scores={dimension: ratio(totals[dimension], totals[f"{dimension}_checks"]) for dimension in DIMENSIONS},
        verdict_consistency=ratio(sum(verdict_pairs), len(verdict_pairs)),
        successful_latency_mean=mean(row["elapsed_seconds"] for row in completed) if completed else None,
        token_rows=len(observed_tokens),
        mean_observed_tokens=mean(tokens for tokens, _ in observed_tokens) if observed_tokens else None,
        valid_findings_per_1000_tokens=ratio(1000 * sum(hits for _, hits in observed_tokens),
                                             sum(tokens for tokens, _ in observed_tokens)),
        measured_cost=[dict(provider=provider, unit=unit, rows=len(values), total=sum(values))
                       for (provider, unit), values in sorted(observed_costs.items())],
        **{f"by_{field}": [stratum_summary(field, value, counter)
                           for value, counter in sorted(stratum.items(), key=lambda item: (item[0] is None, item[0] or 0))]
           for field, stratum in strata.items()},
    )


def stratum_summary(field, value, counter):
    """Counts behind each rate, so small strata stay visible as uncertainty."""
    true_positives = counter["true_positives"]
    return {field: value, "scored": counter["scored"], "correct_verdicts": counter["correct_verdict"],
            "true_positives": true_positives, "false_positives": counter["false_positives"],
            "false_negatives": counter["false_negatives"],
            "recall": ratio(true_positives, true_positives + counter["false_negatives"])}


def read_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs")
    parser.add_argument("adjudications")
    parser.add_argument("--paired", choices=("baseline", "comparison"))
    args = parser.parse_args()
    runs, reviews = read_jsonl(args.runs), read_jsonl(args.adjudications)
    result = paired_comparison(runs, reviews, comparator=args.paired) if args.paired else summarize(runs, reviews)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
