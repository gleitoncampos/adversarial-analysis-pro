# Headless evaluation starter

The corpus contains sixty synthetic cases across six families, with
five calibration and five evaluation cases per family.
Calibration and evaluation contain different cases. The expected fields
are for scoring only. The runner sends the artifact and the common task,
never the expected fields. Keep the regression pilot from #20 as a
separate historical reference.

Run with Python 3.12 or newer and a Codex app-server that supports
structured skill input, using existing authorized authentication:

```sh
python3 evaluation/run.py \
  --revision HEAD --model MODEL --split calibration \
  --case capacity-clean --arm baseline --arm default \
  --output /path/to/approved/private/results.jsonl
```

Replace MODEL with the exact model identifier. Omit the case filter to
run the complete split. Repeat `--model` or use `--repetitions` only
within the authorization for the run. Specify `--skill-source` to use
another Git repository. The runner builds the same candidate archive used by the packaging
command from the pinned commit, installs it and verifies discovery before starting a fresh
read-only thread for each result. Use synthetic artifacts and an
approved private output location. The runner creates a new output file
and retains failures with their error and elapsed time. A missing usage
event yields a null value. Failed turns cause a nonzero exit and stay
outside behavioral scoring.

The baseline receives the same artifact. The comparison arm adds one
simple review-and-rebuttal instruction as a separate control. Report
that comparison as observational unless the harness actually enforces
equivalent resource limits. A timeout is not a token or cost cap. Use the
same measured host, model revision and runtime across arms. The
runner is Native only.

For blinded review, separate answer identifiers from arm names. Use
the frozen expected verdict and findings to score correct verdicts,
material recall, false positives, traceability and severity where
applicable. Review confidence and coverage separately. Include
inconclusive outputs and report execution failures separately. Compare
latency and tokens only for rows with observed values. Fix thresholds,
repetitions, disagreement rules and the budget protocol before
evaluating the held-out split. The corpus includes clean cases with no planted material defect. Results on these cases alone cannot establish general superiority.

To aggregate adjudications, give each review row `case_id`, `model`,
`arm`, `repetition` and `split` from the run, plus `observed_verdict`,
`verdict_correct`, and nonnegative `true_positives`, `false_positives`
and `false_negatives`. For `severity`, `confidence`, `traceability`
and `coverage`, supply `[checks_passed, checks_performed]`. A zero
denominator reports null. Run `python3 evaluation/score.py runs.jsonl
adjudications.jsonl`. Tokens remain separate from any measured costs
added with a provider and unit. The scorer uses actual observed token
rows for its efficiency metric and keeps failed or unscored rows visible.
