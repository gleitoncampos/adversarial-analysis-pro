# Calibration subset on Claude Code at 58f16e8

**Superseded for the comparison plan by
[`claude-code-2bd3416`](../claude-code-2bd3416/),** which runs the same
procedure on the revision now named in the plan. These numbers stay
valid for `58f16e8`.

Skill revision `58f16e8da689056e27cf62191f6f18f79ca48242`, host
`claude-code 2.1.358` through `evaluation/run.py --harness claude-code`,
signed in with a Claude subscription, no API keys or paid tools. The
packaged skill files match `f03b7c3` except
`references/compatibility.md`, which gained the Claude Code rows and one
reworded sentence about the headless runner (+3/-1, from `1cf63cb`); no
instruction file changed. Archive digest
`4afc6de1bd96888edc9fc360139ff0d772f548eca0cb21c9afbc0e9fcbad92f9`.
Split: `calibration` only. Raw prompts, answers and grader notes stay out
of the repository; this directory holds aggregate metrics and the two
synthetic smoke records only.

This run replaces [`claude-code-f9d7b3d`](../claude-code-f9d7b3d/), whose
sessions could read files outside the case workspace. Here every session
ran with `--restricted`, the skill loaded as a local plugin from the
workspace, and the child process had no API credentials in its
environment.

This is not a run of the frozen comparison plan. Those thresholds were set
on gpt-6-luna through Codex at `f03b7c3`; host, models and plan identity
differ here, so no threshold is applied below.

## Procedure

```sh
python evaluation/run.py --harness claude-code --revision 58f16e8 --model claude-haiku-5-5 --split calibration --arm baseline --arm comparison --arm default --token-ceiling 300000 --effort medium --timeout 900 --stop-on-failure --output haiku.jsonl
python evaluation/run.py --harness claude-code --revision 58f16e8 --model claude-sonnet-5-6 --split calibration --case capacity-clean --case timeout-budget --case retry-duplicate --case zero-boundary --case decision-deadline --case required-consent --case product-invite --case offline-path --case causal-cochange --case sample-scope --case general-rebuttal --case logical-counter --arm baseline --arm comparison --arm default --token-ceiling 300000 --effort medium --timeout 900 --stop-on-failure --output sonnet.jsonl
python -m evaluation.adjudicate prepare runs.jsonl evaluation/cases.json packet.jsonl key.jsonl
python -m evaluation.adjudicate unblind blinded-reviews.jsonl key.jsonl reviews.jsonl
python evaluation/score.py runs.jsonl reviews.jsonl
python3 -m evaluation.smoke_install --harness claude-code --revision 58f16e8 --invoke-model MODEL --timeout 600
```

claude-haiku-5-5 ran all 30 calibration cases. claude-sonnet-5-6 ran 12
cases, two per family, one repetition each.

## Execution

All 126 turns completed. None hit the token ceiling. Per model and arm,
[`execution.json`](execution.json) records the counts below and the
host session facts taken from each init event.

| Model | Arm | Completed / planned | Skill listed | Mean tokens | Mean output | Mean latency |
| --- | --- | --- | --- | --- | --- | --- |
| claude-haiku-5-5 | baseline | 30 / 30 | 0 | 6830 | 953 | 6.1 s |
| claude-haiku-5-5 | comparison | 30 / 30 | 0 | 7268 | 1363 | 8.1 s |
| claude-haiku-5-5 | default | 30 / 30 | 30 | 20522 | 4853 | 22.4 s |
| claude-sonnet-5-6 | baseline | 12 / 12 | 0 | 6380 | 703 | 6.5 s |
| claude-sonnet-5-6 | comparison | 12 / 12 | 0 | 6620 | 913 | 8.2 s |
| claude-sonnet-5-6 | default | 12 / 12 | 12 | 46151 | 5032 | 33.0 s |

Tokens add input, cache creation, cached input and output tokens.

Confinement, from the recorded rows:
- 120 tool calls (114 `Read`, 6 `Glob`), all from Default sessions; none
  outside the case workspace and none naming `cases.json`;
- every init event reported `apiKeySource` `none`, no MCP servers, tools
  `Read`, `Glob` and `Grep` only, and permission mode `default`;
- no user skill or plugin was listed. The host's bundled skills and
  `cc-plugin-*` plugins stay listed, as `execution.json` shows.

## Smoke

The fixed synthetic case from `evaluation/smoke_install.py`, one turn per
model, with the same archive:
- [`smoke-claude-sonnet-5-6.json`](smoke-claude-sonnet-5-6.json): skill
  listed, ledger valid, passed;
- [`smoke-claude-haiku-5-5.json`](smoke-claude-haiku-5-5.json): skill
  listed, ledger schema-invalid (a `source` value outside the schema),
  failed.

## Grading

Grading was blind to arm, model, order and usage, but not fully: Default
answers often name their profile in the text. Four fresh Claude graders
scored disjoint batches of the 126 shuffled rows with the same brief as
`f9d7b3d`. A fifth fresh grader scored a random 20% sample (25 rows)
again:
- the graders agreed on all 25 verdicts and all 25 true positive counts;
- they disagreed on 1 of 25 false positive counts, by one.

The graders are the same model family as the reviewers.

## Matched results

Pairs share model, case and repetition. Each command opened its own batch,
so pairs were computed outside the scorer; see
[`paired-by-case-repetition.json`](paired-by-case-repetition.json).

| Model | Default vs | Pairs | Correct verdict | Recall | False positives per case | Mean tokens |
| --- | --- | --- | --- | --- | --- | --- |
| claude-haiku-5-5 | comparison | 30 | 0.600 vs 0.667 | 0.952 vs 0.857 | 1.00 vs 0.80 | 20522 vs 7268 |
| claude-haiku-5-5 | baseline | 30 | 0.600 vs 0.600 | 0.952 vs 0.857 | 1.00 vs 0.67 | 20522 vs 6830 |
| claude-sonnet-5-6 | comparison | 12 | 1.000 vs 1.000 | 1.000 vs 1.000 | 0.08 vs 0 | 46151 vs 6620 |
| claude-sonnet-5-6 | baseline | 12 | 1.000 vs 1.000 | 1.000 vs 1.000 | 0.08 vs 0 | 46151 vs 6380 |

claude-sonnet-5-6 was correct in every arm on its 12 cases, so the subset
cannot separate the arms. On claude-haiku-5-5, every arm missed mostly by
answering `inconclusive` (10 of 12, 9 of 10 and 11 of 12 wrong verdicts
for baseline, comparison and Default). Default raised recall and false
positives together, at about three times the tokens. Unpaired summaries
and rubric scores are in [`score.json`](score.json).
