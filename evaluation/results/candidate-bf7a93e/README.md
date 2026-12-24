# Foundation candidate regression pilot

The tested candidate is commit `bf7a93ee00a7ed91f1e2e3eac0b34c1a65e9d5a7`
from PR #40, with skill metadata version 0.1.0. The tested ZIP digest is
`ccebfb8c0668c6792a87341f0bf2f30261a64261b65527ebdbdcf17cd6c876d8`.
This identifies the candidate before the packaging repairs in this PR.

The four inputs match the frozen regression prompts in commit
`551ddc3c3dea2f56b4ec57b5e7745dcc6b0ad637` from PR #22 byte for byte.
Each case ran once in a fresh managed collaboration thread without the
parent's history. Each thread was assigned GPT-6.2 Sol. The exact model
build, per-run latency and token usage were unavailable. Threads read the
entry point and relevant files directly from the extracted archive and
used Default Native without delegation. The scorers saw the rubric after
the responses were captured, and the executors did not receive it.

| Case | Baseline Default | Candidate Default | Candidate JSON ledger |
| --- | --- | --- | --- |
| Clean capacity plan | 1 / 1 / 0 / 1 | [1 / 1 / 0 / 1](candidate-01.md) | Valid |
| Infeasible window | 1 / 1 / 0 / 1 | [1 / 1 / 0 / 1](candidate-02.md) | Valid |
| Rejected objection | 1 / 1 / 0 / 1 | [1 / 1 / 0 / 1](candidate-03.md) | Valid |
| Missing causal evidence | 1 / 1 / 0 / 1 | [1 / 1 / 0 / 1](candidate-04.md) | Valid |

The four scores denote correct verdict, material finding, material false
positives and traceability, in that order. The candidate retained the
baseline scores and delivered schema-valid, internally referenced JSON
ledgers in all four cases. The previous pilot presented material in text
or tables without a schema-valid JSON ledger. That output contract check
is separate from the frozen rubric. The JSON appeared in fenced blocks.
The frozen prompts prohibit file writes, so this comparison did not test
delivery as a standalone file. The case with insufficient causal
evidence used an inconclusive verdict after all checks possible within
the supplied artifact were completed.

The sample has a ceiling effect on the frozen rubric. It does not
demonstrate improved verdict accuracy or cost effectiveness. The actual
Codex app-server detected and accepted the explicit skill invocation,
then timed out waiting for the network. This pilot exercises manual
loading. The #21 registered skill run, model telemetry and broader
benchmark remain pending.
