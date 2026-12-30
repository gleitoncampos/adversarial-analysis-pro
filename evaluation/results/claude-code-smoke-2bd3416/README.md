# Claude Code smoke at 2bd3416

Skill revision `2bd3416fd9a1b9076c22ebd630b48dca90149b5c`, host
`claude-code 2.1.358`, signed in with a Claude subscription, no API keys.
Archive digest
`fb3145dea9ddcf5a13d1aa9e62bff083a81a53c2b0607e76106ed5499783dd0c`.
Only the synthetic case from `evaluation/smoke_install.py`; no benchmark
case, split or threshold is involved.

```sh
python3 -m evaluation.smoke_install --harness claude-code --revision 2bd3416 --invoke-model MODEL --timeout 600
```

## Cause

At `1a6b9b7`, three claude-haiku-5-5 turns made no tool call and returned
no fenced ledger, so the smoke failed with `Expected one distinct fenced
JSON ledger`. Each answer gave the same reason, for example: "You asked me
to use only the supplied text, so I did not open those files." The model
read the prompt's "Use only that text" as forbidding the skill's own
profile, template and schema files. claude-sonnet-5-6 read them and passed.

`2bd3416` adds one sentence to `SKILL.md`: the skill files are the method,
not evidence or external sources, and are read even when the user limits
analysis to the supplied text. The prompt and the smoke checks are
unchanged.

This sentence is an instruction change, so skill behaviour differs from
`f03b7c3`, the revision frozen in
[`comparison-plan.md`](../../comparison-plan.md). The final comparison will
use the new revision after a new calibration. The Claude Code
calibration is in [`claude-code-2bd3416`](../claude-code-2bd3416/); the
Codex calibration has not been run yet. The thresholds are unchanged.

## Results

| Record | Model | Tool calls | Ledger | Status |
| --- | --- | --- | --- | --- |
| [`smoke-claude-haiku-5-5-1.json`](smoke-claude-haiku-5-5-1.json) | claude-haiku-5-5 | 7 | valid | passed |
| [`smoke-claude-haiku-5-5-2.json`](smoke-claude-haiku-5-5-2.json) | claude-haiku-5-5 | 7 | coverage dependency names assumption `A1`, not a coverage unit | failed |
| [`smoke-claude-haiku-5-5-3.json`](smoke-claude-haiku-5-5-3.json) | claude-haiku-5-5 | 6 | robust verdict with an in-scope unit not inspected | failed |
| [`smoke-claude-sonnet-5-6.json`](smoke-claude-sonnet-5-6.json) | claude-sonnet-5-6 | 14 | valid | passed |

Every haiku turn now opens the profile, template, example ledger and
schema and delivers one ledger. Not every file is read: runs 1 and 3
skipped `references/methods.md`, which `SKILL.md` asks for. The
two remaining failures are ledger defects that `tools/validate_analysis.py`
rejects as designed; the checks were not relaxed. Run 2 also concluded
`viable_with_conditions`, which the smoke would reject next. These are
treated as a limit of claude-haiku-5-5 on this contract.

## Limits

- Three haiku turns and one sonnet turn; no rate is claimed.
- Default effort; no `--effort` was passed.
