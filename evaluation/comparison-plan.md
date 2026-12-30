# Comparison plan for the held-out run

Freeze the case revisions, grading rules, comparator instruction,
thresholds and exclusions in a reviewable record before opening the
held-out results. Use the calibration split to choose numeric thresholds.
Record the materially useful improvement and the highest acceptable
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
`evaluation/results/calibration-f03b7c3/`, before any evaluation-split run.
This replaces the thresholds frozen from
`evaluation/results/benchmark-901ed86/`, because that calibration used an
older skill revision and grading brief. Every arm runs on revision
`2bd3416` with `--token-ceiling 300000 --effort medium`. The candidate is
the Default arm. The reference is the simple-review comparator, paired by
case on the same model, host and repetition. Each criterion is judged
separately:

1. Recall: the candidate is at most 0.05 lower (non-inferiority).
2. False positives: the candidate adds at most 0.10 per case (3 per 30
   cases).
3. Correct verdict rate: the candidate gains at least 0.05 absolute.

Recall is no longer a superiority criterion. The comparator's recall was
0.968 in calibration, so a 0.10 gain is impossible. The improvement
criterion moves to correct verdicts, the only metric with room to move.
The 0.05 margins equal about one case in 20 pairs. Smaller differences are
within the observed run-to-run spread.

Calibration result (27 pairs on gpt-6-luna; the run stopped at the account
quota): criterion 1 passes (1.000 against 1.000), criterion 2 passes (no
added false positives), and criterion 3 fails (0.704 against 0.741).
Revising the corpus, prompt or rubric requires a new calibration run and
new thresholds.

Revision `2bd3416` replaces `f03b7c3`. It adds one `SKILL.md` sentence:
the skill files are the method and are read even when the request limits
analysis to the supplied text. The thresholds above stay as frozen; the
corpus, prompt and rubric are unchanged. Calibration at `2bd3416`:
- Claude Code, in `evaluation/results/claude-code-2bd3416/`
  (claude-haiku-5-5 on 30 cases, claude-sonnet-5-6 on 12), with no
  threshold applied;
- Codex on gpt-6-luna, not run yet.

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
