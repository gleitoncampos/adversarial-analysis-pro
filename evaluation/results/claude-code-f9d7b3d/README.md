# Calibration subset on Claude Code at f9d7b3d

**Invalid; superseded by [`claude-code-58f16e8`](../claude-code-58f16e8/).**
These sessions ran without `--restricted`, so `Read`, `Glob` and `Grep`
could open any absolute path, including `evaluation/cases.json` with the
expected findings for every split. A probe on the same host read a canary
file outside the workspace. The rows recorded no tool calls, so a read of
the answer key cannot be ruled out, although no answer mentions
`cases.json` or a path outside the case workspace. Kept for history only;
do not cite these numbers.

Skill revision `f9d7b3d66b666c2d57e02704235c3fb1eaaf6ff1`, host
`claude-code 2.1.358` through `evaluation/run.py --harness claude-code`,
signed in with a Claude subscription, no API keys or paid tools. The
packaged skill files are identical to `f03b7c3`; only `evaluation/`
changed. Archive digest
`2c211610768e10f574257c906ca37a32f6229b86fb04eae2274d07e265a3c384`.
Split: `calibration` only. Raw prompts, answers and grader notes stay out
of the repository; this directory holds aggregate metrics only.

This is not a run of the frozen comparison plan. Those thresholds were set
on gpt-6-luna through Codex at `f03b7c3`; host, models and plan identity
differ here, so no threshold is applied below.

## Procedure

```sh
python evaluation/run.py --harness claude-code --revision f9d7b3d --model claude-haiku-5-5 --split calibration --arm baseline --arm comparison --arm default --token-ceiling 300000 --effort medium --timeout 900 --stop-on-failure --output haiku.jsonl
python evaluation/run.py --harness claude-code --revision f9d7b3d --model claude-sonnet-5-6 --split calibration --case capacity-clean --case timeout-budget --case retry-duplicate --case zero-boundary --case decision-deadline --case required-consent --case product-invite --case offline-path --case causal-cochange --case sample-scope --case general-rebuttal --case logical-counter --arm baseline --arm comparison --arm default --token-ceiling 300000 --effort medium --timeout 900 --stop-on-failure --output sonnet.jsonl
python -m evaluation.adjudicate prepare runs.jsonl evaluation/cases.json packet.jsonl key.jsonl
python -m evaluation.adjudicate unblind blinded-reviews.jsonl key.jsonl reviews.jsonl
python evaluation/score.py runs.jsonl reviews.jsonl
```

claude-haiku-5-5 ran all 30 calibration cases. claude-sonnet-5-6 ran 12
cases, two per family, one repetition each.

## Execution

All 126 turns completed. None hit the token ceiling. The skill was listed
in the session for every `default` turn and absent from every baseline
and comparison turn.

| Model | Arm | Completed / planned | Mean tokens | Mean output | Mean latency |
| --- | --- | --- | --- | --- | --- |
| claude-haiku-5-5 | baseline | 30 / 30 | 7777 | 975 | 6.2 s |
| claude-haiku-5-5 | comparison | 30 / 30 | 8123 | 1292 | 7.7 s |
| claude-haiku-5-5 | default | 30 / 30 | 16511 | 3568 | 17.5 s |
| claude-sonnet-5-6 | baseline | 12 / 12 | 7264 | 662 | 6.1 s |
| claude-sonnet-5-6 | comparison | 12 / 12 | 7588 | 956 | 8.2 s |
| claude-sonnet-5-6 | default | 12 / 12 | 61057 | 5459 | 34.3 s |

Tokens add input, cache creation, cached input and output tokens.

## Grading

Grading was blind to arm, model, order and usage, but not fully: Default
answers often name their profile in the text. Four fresh Claude graders
scored disjoint batches of the 126 shuffled rows with a fixed brief. A
fifth fresh grader scored a random 20% sample (25 rows) again:
- the graders agreed on all 25 verdicts;
- they agreed on every true positive count and disagreed on 7 of 25
  false positive counts, each by one.

The false positive counts are therefore less reliable than the verdicts.
The brief is not the one used for `f03b7c3`, which was not preserved, so
the two directories are not directly comparable. The graders are the same
model family as the reviewers.

## Matched results

Pairs share model, case and repetition. Each command opened its own batch,
so pairs were computed outside the scorer; see
[`paired-by-case-repetition.json`](paired-by-case-repetition.json).

| Model | Default vs | Pairs | Correct verdict | Recall | False positives per case | Mean tokens |
| --- | --- | --- | --- | --- | --- | --- |
| claude-haiku-5-5 | comparison | 30 | 0.633 vs 0.600 | 0.952 vs 0.905 | 1.50 vs 0.47 | 16511 vs 8123 |
| claude-haiku-5-5 | baseline | 30 | 0.633 vs 0.600 | 0.952 vs 0.857 | 1.50 vs 0.50 | 16511 vs 7777 |
| claude-sonnet-5-6 | comparison | 12 | 1.000 vs 1.000 | 1.000 vs 1.000 | 0 vs 0 | 61057 vs 7588 |
| claude-sonnet-5-6 | baseline | 12 | 1.000 vs 1.000 | 1.000 vs 1.000 | 0 vs 0 | 61057 vs 7264 |

claude-sonnet-5-6 was correct in every arm on its 12 cases, so the subset
cannot separate the arms. On claude-haiku-5-5, every arm missed mostly by
answering `inconclusive` on clean or conditional cases (11 of 12, 10 of
12 and 10 of 11 wrong verdicts for baseline, comparison and Default).
Default tripled the false positives: grader notes describe it listing
stipulated premises as unverified defects, with architecture, general and
product cases carrying most of the increase. Unpaired summaries and rubric scores are in
[`score.json`](score.json).
