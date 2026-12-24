# Clean Codex installation and Native run

The tested skill is commit `ed1dc9e9b1a2a5e25d777cc9c0d72aba75e4416d`
with skill metadata version 0.1.0. The verified ZIP digest is
`09539f07389cae7549168c25211cf0affcd2fefa9485eb75471683f8b5d6ac2d`.
The host was `codex-cli 0.178.0` signed in with a ChatGPT account, without
API keys, Deep Research Pro, delegation or other paid tools.

## Procedure

From a checkout of the tested commit, with `requirements-validation.txt`
installed:

```sh
python3 -m evaluation.smoke_install --revision ed1dc9e9b1a2a5e25d777cc9c0d72aba75e4416d --invoke-model gpt-6-luna --timeout 600
```

The command builds and verifies the package, installs it into an empty
project with an isolated `CODEX_HOME`, asks the app-server to list the
enabled skill, then runs one Default Native turn on the fixed synthetic
schedule case with an explicit skill invocation. The ChatGPT account
listed only `gpt-6-luna` and `gpt-5.6-luna` through `model/list`;
`gpt-6.2-sol` was rejected as unsupported for ChatGPT accounts.

## Results

| Run | Model | Discovered | Invocation acknowledged | Verdict in report | JSON ledger | Tokens (total / output) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | gpt-6-luna | Yes | Yes | Robust within scope | Missing | 61230 / 434 |
| 2 | gpt-6-luna | Yes | Yes | Robust within scope | Missing | 26418 / 348 |
| 3 | gpt-6-luna | Yes | Yes | Robust within scope | Schema-invalid | 28899 / 1517 |
| 4 | gpt-5.6-luna | Yes | Yes | Robust within scope | Schema-invalid | 69626 / 1523 |

Run 1 is [reproduced verbatim](run-01.md). Every report gave the expected
verdict and cited S1 and S2. Every run marked the smoke `failed` because
SKILL.md requires a distinct schema-valid JSON ledger for Default, and no
run delivered one. Run 3 gave `target` as free text where the schema expects
a structured object; run 4 returned an ad hoc JSON object instead of the
ledger template.

## Limitations

Installation, discovery and explicit Native invocation work in a clean
Codex project. The Default ledger contract was not met by the two models
available to a ChatGPT account. The earlier GPT-6.2 Sol pilot in
[candidate-bf7a93e](../candidate-bf7a93e/README.md) did deliver valid
ledgers, so ledger compliance appears model dependent. This is one
synthetic case with four turns; it measures neither verdict accuracy nor
cost effectiveness.
