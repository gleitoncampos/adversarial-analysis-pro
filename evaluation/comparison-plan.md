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
and Multiagent separately. The current Codex runner submits a fixed
single Native turn and enforces a local time limit. It does not implement
an equal-token or equal-cost ceiling.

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
