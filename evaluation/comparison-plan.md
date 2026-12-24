# Comparison plan for the held-out run

Freeze the case revisions, grading rules, comparator instruction,
thresholds and exclusions in a reviewable record before opening the
held-out results. Use the calibration split to choose numeric thresholds.
Record materially useful improvement in recall and the highest acceptable
false-positive increase as separate criteria. Do not choose the values
from the held-out results.

Pair arms by case, model revision, host, runtime and repetition. Keep the
no-skill baseline and the simple-review comparator. For a genuinely
equal-resource comparison, the host must expose an enforceable limit of
the same kind for every arm. Set common input scope, reasoning effort
and maximum output or token allowance when supported. If using paid
resources, record the authorized provider-specific ceiling before the
run. Keep unknown usage and limit differences explicit. Report Native
and Multiagent separately. The current Codex runner submits one turn per
attempt and enforces a local time limit. With `--token-ceiling`, it sends
`turn/interrupt` once cumulative usage reported for the thread and its
spawned sub-agents exceeds the ceiling, and records `budget_exceeded`.
The ceiling is the same for every arm but is applied after each usage
update, so a row can overshoot by one update. It is not an equal-cost
ceiling.

## Frozen thresholds

Chosen from the calibration run in
`evaluation/results/benchmark-901ed86/`, before any evaluation-split run.
The candidate is the Default arm. The reference is the simple-review
comparator, paired by case on the same model, host and repetition. Each
criterion is judged separately:

1. Recall: the candidate gains at least 0.10 absolute.
2. False positives: the candidate adds at most 0.10 per case (3 per 30
   cases).
3. Correct verdict rate: the candidate is at most 0.05 lower.

Calibration result: criteria 1 and 2 both fail. The recall gain was 0.048,
and the arm added 6 false positives (0.20 per case). Criterion 3 passes
(0.033 lower). Revising the corpus, prompt or rubric requires a new
calibration run and new thresholds.

Keep the corpus split fixed. Preserve the separate small regression
pilot for the v0.1.0 comparison and identify any cases promoted from
calibration to a new evaluation corpus by revision. Do not put one
source artifact and its variants in both splits.

Remove arm and run order identifiers from the grading view where
possible. Score case-level outputs against the frozen answer key.
Escalate disagreements over a material finding to a second reviewer.
Report observed uncertainty with counts by case family and repetition.
Retain eligible failures, inconclusive verdicts and unknown usage.
Report conclusions at the strength justified by the number of
completed pairs and actual budget comparability.
