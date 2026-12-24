# Calibration benchmark on 901ed86

Skill revision `901ed86b7040003c7c5b1c5ddd467e0f8d6ea605`, host
`codex-cli 0.178.0` signed in with a ChatGPT account, no API keys or paid
tools. Split: `calibration` (30 cases, 5 per family), one repetition, single
Native turn, local timeout 300 s. Raw prompts, answers and grader notes are
kept out of the repository; this directory holds only aggregate metrics.

## Procedure

```sh
python -m evaluation.run --split calibration --arm baseline --arm comparison --arm default --model gpt-6-luna --revision 901ed86b7040003c7c5b1c5ddd467e0f8d6ea605 --timeout 300 --output runs.jsonl
python -m evaluation.adjudicate prepare runs.jsonl evaluation/cases.json packet.jsonl key.jsonl
python -m evaluation.adjudicate unblind reviews.jsonl key.jsonl reviews-unblind.jsonl
python evaluation/score.py runs.jsonl reviews-unblind.jsonl [--paired baseline|comparison]
```

A second model, `gpt-5.6-luna`, ran one calibration case per family in the
`baseline` and `default` arms (12 turns). The ChatGPT account lists only
these two models. 102/102 turns completed with no transport error. Grading
was blind: the packet carried no arm, model or order identifiers, and three
fresh graders each scored one third of it against the frozen answer key.

## Results

| Model | Arm | Turns | Correct verdict | Precision | Recall | False positives | Mean tokens | Mean output | Mean latency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6-luna | baseline | 30 | 0.700 | 0.842 | 0.762 | 3 | 21702 | 170 | 5.6 s |
| gpt-6-luna | comparison | 30 | 0.600 | 0.783 | 0.857 | 5 | 23551 | 245 | 7.0 s |
| gpt-6-luna | default | 30 | 0.567 | 0.633 | 0.905 | 11 | 42685 | 1078 | 22.6 s |
| gpt-5.6-luna | baseline | 6 | 0.833 | 0.714 | 1.000 | 2 | 39525 | 733 | 17.0 s |
| gpt-5.6-luna | default | 6 | 0.833 | 0.833 | 1.000 | 1 | 99830 | 3155 | 61.3 s |

Rubric scores (severity, confidence, traceability, coverage) and the paired
views are in [`score.json`](score.json),
[`score-paired-baseline.json`](score-paired-baseline.json) and
[`score-paired-comparison.json`](score-paired-comparison.json).

Correct verdicts on gpt-6-luna by family (baseline / comparison / default,
out of 5): architecture 2/2/2, code 3/3/3, decision 5/5/4, general 4/2/2,
product 3/2/2, research 4/4/4.

## Reading

On gpt-6-luna the Default arm raised recall over both comparators but
lowered precision and verdict accuracy, at about twice the tokens and three
times the latency of the simple-review comparator. The gpt-5.6-luna subset
is too small (6 pairs) to support a direction.

Many answers declined to accept the case artifact as evidence. The runner
appends `case["artifact"]` to the prompt (verified on the recorded prompts),
but the calibration artifacts are short claim lists, and models often
answered that the underlying code or document was not supplied. Counts of
answers making that claim: gpt-6-luna baseline 13/30, comparison 14/30,
default 8/30; gpt-5.6-luna 1/6 in each arm. This is a corpus-framing
threat that affects every arm; changing the cases requires recalibration.

## Limits

- One repetition: no verdict-consistency measure.
- One grader per row; no second-reviewer escalation was run.
- No equal-token or equal-cost ceiling; arms differ in actual usage.
- Native only; Multiagent was not tested.
- Model choice limited by the ChatGPT account (no `gpt-6.2-sol`).
