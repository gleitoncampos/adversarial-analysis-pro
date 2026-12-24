# Calibration benchmark on f03b7c3 (partial)

Skill revision `f03b7c3e9147b0437f8ddfbfb40c835f3d147f4b`, host
`codex-cli 0.178.0` signed in with a ChatGPT account, no API keys or paid
tools. Split: `calibration` (30 cases, 5 per family). Common settings for
every arm: `--token-ceiling 300000 --effort medium --timeout 900`. Raw
prompts, answers and grader notes stay out of the repository; this
directory holds aggregate metrics only.

## Procedure

Five batches started at the same time, one per command:

```sh
python evaluation/run.py --revision f03b7c3 --model gpt-6-luna --split calibration --arm baseline --arm comparison --repetitions 3 --token-ceiling 300000 --effort medium --timeout 900 --output l6-bc.jsonl
python evaluation/run.py ... --model gpt-6-luna --arm light --arm default --repetitions 3 ... --output l6-ld.jsonl
python evaluation/run.py ... --model gpt-6-luna --arm heavy --repetitions 3 ... --output l6-h.jsonl
python evaluation/run.py ... --model gpt-6-luna --arm multiagent --repetitions 1 ... --output l6-ma.jsonl
python evaluation/run.py ... --model gpt-5.6-luna --arm baseline --arm comparison --arm default --repetitions 1 ... --output l56.jsonl
python -m evaluation.adjudicate prepare runs.jsonl evaluation/cases.json packet.jsonl key.jsonl
python -m evaluation.adjudicate unblind blinded-reviews.jsonl key.jsonl reviews.jsonl
python evaluation/score.py runs.jsonl reviews.jsonl
```

## Execution

The run stopped early. After about 11.8 million tokens (cached input
included), the account hit its Codex usage limit, and every later turn
failed with "You've hit your usage limit". The limit resets on
2027-01-20. Of 570 planned turns, 341 completed. All 229 failures have
that error, and no turn hit the token ceiling.

| Model | Arm | Completed / planned | Mean tokens | Mean output | Mean latency |
| --- | --- | --- | --- | --- | --- |
| gpt-6-luna | baseline | 90 / 90 | 11354 | 130 | 4.4 s |
| gpt-6-luna | comparison | 90 / 90 | 11440 | 199 | 5.7 s |
| gpt-6-luna | light | 28 / 90 | 28121 | 518 | 12.1 s |
| gpt-6-luna | default | 27 / 90 | 33309 | 1684 | 33.0 s |
| gpt-6-luna | heavy | 32 / 90 | 36404 | 1984 | 38.5 s |
| gpt-6-luna | multiagent | 30 / 30 | 183183 | 1629 | 35.0 s |
| gpt-5.6-luna | baseline | 15 / 30 | 9961 | 226 | 6.4 s |
| gpt-5.6-luna | comparison | 15 / 30 | 10108 | 357 | 8.6 s |
| gpt-5.6-luna | default | 14 / 30 | 76568 | 3641 | 70.9 s |

Multiagent tokens include the three sub-agent threads of each turn; its
mean output counts the parent thread only.
Light, default and heavy completed only the first 9 to 11 cases in run
order, so those cases are mostly architecture and code.

## Grading

Grading was blind. The packet held 341 shuffled rows with no arm, model,
order or usage fields. Eight fresh graders scored disjoint batches with a
fixed brief. Two more fresh graders scored a random 20% sample (68 rows)
again:
- the graders disagreed on 1 of 68 verdicts;
- they disagreed on 1 of 68 true or false positive counts. That row was
  escalated and adjudicated as zero false positives, because the extra
  point restated D1 and D2.

## Matched results

Pairs share model, case and repetition. The scorer's `--paired` view needs
one batch, and each command above opened its own, so the pairs were
computed outside the scorer. Revision, host, ceiling and effort match; see
[`paired-by-case-repetition.json`](paired-by-case-repetition.json).

| Model | Candidate vs comparison | Pairs | Correct verdict | Recall | False positives | Mean tokens |
| --- | --- | --- | --- | --- | --- | --- |
| gpt-6-luna | light | 28 | 0.643 vs 0.750 | 0.955 vs 1.000 | 0 vs 0 | 28121 vs 11479 |
| gpt-6-luna | default | 27 | 0.704 vs 0.741 | 1.000 vs 1.000 | 0 vs 0 | 33309 vs 11478 |
| gpt-6-luna | heavy | 32 | 0.719 vs 0.719 | 1.000 vs 0.962 | 1 vs 0 | 36404 vs 11475 |
| gpt-6-luna | multiagent | 30 | 0.800 vs 0.800 | 1.000 vs 0.952 | 0 vs 0 | 183183 vs 11437 |
| gpt-5.6-luna | default | 14 | 0.714 vs 0.786 | 1.000 vs 1.000 | 0 vs 0 | 76568 vs 10118 |

Against the no-skill baseline, the same pairs give correct verdict rates
of 0.786 (light pairs), 0.778 (default), 0.750 (heavy), 0.800
(multiagent) and 0.786 (gpt-5.6-luna). Unpaired summaries, rubric scores
and verdict consistency are in [`score.json`](score.json).

Correct verdicts on gpt-6-luna by family:

| Arm | Architecture | Code | Decision | General | Product | Research |
| --- | --- | --- | --- | --- | --- | --- |
| baseline | 8/15 | 10/15 | 15/15 | 15/15 | 9/15 | 15/15 |
| comparison | 9/15 | 8/15 | 15/15 | 14/15 | 9/15 | 15/15 |
| light | 6/13 | 2/3 | 3/3 | 1/3 | 3/3 | 3/3 |
| default | 6/12 | 3/3 | 3/3 | 1/3 | 3/3 | 3/3 |
| heavy | 9/15 | 4/5 | 3/3 | 1/3 | 3/3 | 3/3 |
| multiagent | 3/5 | 4/5 | 5/5 | 4/5 | 3/5 | 5/5 |

## Reading

- **Recall is at ceiling.** Every arm finds the planted finding in at least
  95% of rows, so the corpus cannot show a recall gain larger than about
  0.05.
- **False positives are near zero** in every arm.
- **Verdicts do not improve.** No Native skill arm beat the comparator on
  correct verdicts; light, default and gpt-5.6-luna default were lower.
- **Cost:** the skill arms used about 3 times the comparator's tokens.
  Multiagent matched the comparator's verdicts at 16 times the tokens.
- **Deeper levels:** default and heavy score above light on their matched
  cases, but none beats the simple comparator.

Recall here is much higher than in
[benchmark-901ed86](../benchmark-901ed86/README.md) (baseline 0.98 vs
0.76). The grading brief and the graders changed, so the two runs are not
comparable.

## Limits

- Partial: light, default and heavy cover 9 to 11 of 30 cases, mostly
  architecture and code. gpt-5.6-luna covers 14 to 15 cases per arm.
- The graders are one model family (Claude) grading another (GPT). There
  was no human grader.
- As in benchmark-901ed86, some answers said the evidence was not
  supplied, even though the runner appends the artifact to the prompt.
- No equal-cost ceiling. The common token ceiling never triggered.
