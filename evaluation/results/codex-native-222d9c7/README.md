# Default ledger on Codex after the record-shape instructions

The tested skill is commit `222d9c737887ba980ead04ba5c6cdfca4b1fc8d8`
with skill metadata version 0.1.0. The verified ZIP digest is
`a8bbc722ddc9e6201cbe7021ab69e16219700e1699528e7ac69616f97daff1a9`.
The host was `codex-cli 0.178.0` signed in with a ChatGPT account, without
API keys or paid tools. The case, procedure and validator are the same as
in [codex-native-ed1dc9e](../codex-native-ed1dc9e/README.md):

```sh
python3 -m evaluation.smoke_install --revision 222d9c737887ba980ead04ba5c6cdfca4b1fc8d8 --invoke-model MODEL --timeout 600
```

## What changed from ed1dc9e

Probes on `ed1dc9e` logged which files each turn read. The model read
`SKILL.md` and sometimes `templates/ledger.json`, but never the example,
data contract or schema that hold the record shapes, and wrote `target` as
text or an ad hoc object. This revision:

- tells Default and Heavy runs to read
  `templates/examples/partial-ledger.json` and to give every record its
  shape;
- adds one record of each previously empty type to that example;
- asks for a check against `schemas/analysis-v1.schema.json` before
  delivery.

Two further instructions were measured and reverted:
- an optional `jsonschema` check through standard input: no turn ran it,
  2 of 5 runs passed;
- naming the four `target` fields: the five runs per model fell to 0/5
  (gpt-6-luna) and 2/5 (gpt-5.6-luna), with failures moving to `state`.

## Results

| Run | Model | Discovered | Ledger | Verdict | Tokens (total / output) | Failure |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | gpt-6-luna | Yes | Valid | Robust within scope | 53173 / 1840 | |
| 2 | gpt-6-luna | Yes | Valid | Robust within scope | 38637 / 1639 | |
| 3 | gpt-6-luna | Yes | Valid | Robust within scope | 30440 / 1539 | |
| 4 | gpt-6-luna | Yes | Schema-invalid | Robust within scope | 27089 / 661 | `target` with invented fields |
| 5 | gpt-6-luna | Yes | Schema-invalid | Robust within scope | 26957 / 521 | `target` with invented fields |
| 6 | gpt-5.6-luna | Yes | Valid | Robust within scope | 116528 / 3384 | |
| 7 | gpt-5.6-luna | Yes | Rejected | Not stated as robust | 89731 / 4236 | claim depends on undefined `A1` |
| 8 | gpt-5.6-luna | Yes | Valid | Robust within scope | 113568 / 3537 | |
| 9 | gpt-5.6-luna | Yes | Valid | Robust within scope | 145733 / 3867 | |
| 10 | gpt-5.6-luna | Yes | Valid | Robust within scope | 51577 / 2846 | |

Valid ledgers: gpt-6-luna 3/5, gpt-5.6-luna 4/5. On `ed1dc9e` the same
models gave 0/4. Run 1 is [reproduced verbatim](run-01.md); other raw
answers are kept out of the repository.

## Limitations

One synthetic case and five turns per model. Pass rates moved by up to
three runs between revisions with one-sentence prompt changes, so these
figures carry wide uncertainty. Ledger conformance on Codex remains model
dependent; installation, discovery and explicit invocation worked in all
ten runs.
