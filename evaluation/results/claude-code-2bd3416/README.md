# Calibration subset on Claude Code at 2bd3416

Skill revision `2bd3416fd9a1b9076c22ebd630b48dca90149b5c`, host
`claude-code 2.1.358` through `evaluation/run.py --harness claude-code`,
signed in with a Claude subscription, no API keys or paid tools. The
packaged skill files differ from `58f16e8` by the `SKILL.md` sentence
from `2bd3416` (the skill files are the method and are read even when
the request limits analysis to the supplied text) and by the Claude Code
rows in `references/compatibility.md` from `2a1e5ab`. Archive
digest `fb3145dea9ddcf5a13d1aa9e62bff083a81a53c2b0607e76106ed5499783dd0c`,
the same as the [smoke at 2bd3416](../claude-code-smoke-2bd3416/).
Split: `calibration` only. Raw prompts, answers and grader notes stay out
of the repository; this directory holds aggregate metrics only.

This run calibrates Claude Code on the revision named in
[`comparison-plan.md`](../../comparison-plan.md). It replaces
[`claude-code-58f16e8`](../claude-code-58f16e8/) as the Claude Code
calibration for that plan, with the same confinement: every session ran
with `--restricted`, the skill loaded as a local plugin from the
workspace, and the child process had no API credentials in its
environment. The frozen thresholds were set on gpt-6-luna through Codex
at `f03b7c3` and are not applied below; the Codex calibration at
`2bd3416` has not been run.

## Procedure

```sh
python evaluation/run.py --harness claude-code --revision 2bd3416 --model claude-haiku-5-5 --split calibration --arm baseline --arm comparison --arm default --token-ceiling 300000 --effort medium --timeout 900 --stop-on-failure --output haiku.jsonl
python evaluation/run.py --harness claude-code --revision 2bd3416 --model claude-sonnet-5-6 --split calibration --case capacity-clean --case timeout-budget --case retry-duplicate --case zero-boundary --case decision-deadline --case required-consent --case product-invite --case offline-path --case causal-cochange --case sample-scope --case general-rebuttal --case logical-counter --arm baseline --arm comparison --arm default --token-ceiling 300000 --effort medium --timeout 900 --stop-on-failure --output sonnet.jsonl
python -m evaluation.adjudicate prepare runs.jsonl evaluation/cases.json packet.jsonl key.jsonl
python -m evaluation.adjudicate unblind blinded-reviews.jsonl key.jsonl reviews.jsonl
python evaluation/score.py runs.jsonl reviews.jsonl
```

claude-haiku-5-5 ran all 30 calibration cases. claude-sonnet-5-6 ran the
same 12 cases as `58f16e8`, two per family, one repetition each. No
smoke was rerun; the smoke records at this revision are in
[`claude-code-smoke-2bd3416`](../claude-code-smoke-2bd3416/).

## Execution

All 126 turns completed. None hit the token ceiling; the largest Default
row used 94979 tokens. Per model and arm,
[`execution.json`](execution.json) records the counts below and the
host session facts taken from each init event.

| Model | Arm | Completed / planned | Skill listed | Mean tokens | Mean output | Mean latency |
| --- | --- | --- | --- | --- | --- | --- |
| claude-haiku-5-5 | baseline | 30 / 30 | 0 | 6808 | 932 | 5.9 s |
| claude-haiku-5-5 | comparison | 30 / 30 | 0 | 7144 | 1239 | 7.4 s |
| claude-haiku-5-5 | default | 30 / 30 | 30 | 63700 | 12767 | 53.2 s |
| claude-sonnet-5-6 | baseline | 12 / 12 | 0 | 6326 | 649 | 6.2 s |
| claude-sonnet-5-6 | comparison | 12 / 12 | 0 | 6605 | 899 | 7.9 s |
| claude-sonnet-5-6 | default | 12 / 12 | 12 | 51758 | 5075 | 33.4 s |

Tokens add input, cache creation, cached input and output tokens.

claude-haiku-5-5 Default now opens the skill files: 237 tool calls in 30
sessions against 120 in 42 Default sessions at `58f16e8`, and
`references/methods.md` read in 26 of 30. One session made no tool call.
Mean tokens rose from 20522 to 63700 and mean output from 4853 to 12767.

Confinement, from the recorded rows:
- 339 tool calls (309 `Read`, 30 `Glob`), all from Default sessions;
  none outside the case workspace and none naming `cases.json`;
- every init event reported `apiKeySource` `none`, no MCP servers, tools
  `Read`, `Glob` and `Grep` only, and permission mode `default`;
- no user skill or plugin was listed. The host's bundled skills and
  `cc-plugin-*` plugins stay listed, as `execution.json` shows.

## Grading

Grading was blind to arm, model, order and usage, but not fully: Default
answers often name their profile in the text. Four fresh Claude graders
scored disjoint batches of the 126 shuffled rows with the same brief as
`58f16e8` (identical SHA-256). A fifth fresh grader scored a random 20%
sample (25 rows) again:
- the graders agreed on all 25 verdicts and all 25 true positive counts;
- they disagreed on 1 of 25 false positive counts, by one.

The graders are the same model family as the reviewers.

## Matched results

Pairs share model, case and repetition. Each command opened its own batch,
so pairs were computed outside the scorer; see
[`paired-by-case-repetition.json`](paired-by-case-repetition.json).

| Model | Default vs | Pairs | Correct verdict | Recall | False positives per case | Mean tokens |
| --- | --- | --- | --- | --- | --- | --- |
| claude-haiku-5-5 | comparison | 30 | 0.633 vs 0.600 | 0.952 vs 0.952 | 0.63 vs 0.47 | 63700 vs 7144 |
| claude-haiku-5-5 | baseline | 30 | 0.633 vs 0.600 | 0.952 vs 0.857 | 0.63 vs 0.50 | 63700 vs 6808 |
| claude-sonnet-5-6 | comparison | 12 | 1.000 vs 1.000 | 1.000 vs 1.000 | 0 vs 0 | 51758 vs 6605 |
| claude-sonnet-5-6 | baseline | 12 | 1.000 vs 1.000 | 1.000 vs 1.000 | 0 vs 0 | 51758 vs 6326 |

claude-sonnet-5-6 was correct in every arm on its 12 cases, so the subset
cannot separate the arms. On claude-haiku-5-5, every arm missed mostly by
answering `inconclusive` (12 of 12, 11 of 12 and 10 of 11 wrong verdicts
for baseline, comparison and Default). Default matched the comparator's
recall and added 5 false positives in 30 cases, at about nine times its
tokens. Grader notes on Default false positives describe supplied figures
or stated premises treated as unsourced defects. Unpaired summaries and
rubric scores are in [`score.json`](score.json).
