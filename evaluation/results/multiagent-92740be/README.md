# Default Multiagent with real sub-agents

The tested skill is commit `92740be7ca136949edc06876da82cf5ebf9d51b1`
with skill metadata version 0.1.0. The verified ZIP digest is
`cff028fb0c63999bb70b5b8829e093c8cb986434f533e7bc22b044a3da28d4a6`.
Both hosts were signed in with subscriptions, without API keys or paid
tools. Agent counts come from host protocol items or tool results, never
from answer text. Ledgers were checked with `tools/validate_analysis.py`.

## Codex CLI app-server 0.178.0

Model gpt-6-luna, effort `medium`, six calibration cases, the
`multiagent` arm of `evaluation/run.py` at this branch.

On threads started with `"ephemeral": true`, no run spawned a sub-agent
(0 of 9). The answers reported spawn failures such as "host reported no
rollout for the thread". With `"ephemeral": false`, every run spawned two
critics and one arbiter as separate threads:

| Case | Agents | Parent tokens | Agent tokens | Seconds | Ledger |
| --- | --- | --- | --- | --- | --- |
| capacity-clean | 3 | 110340 | 81762 | 37.2 | Schema-invalid (`target` as text) |
| retry-duplicate | 3 | 76082 | 57943 | 15.0 | No JSON block |
| decision-deadline | 3 | 120458 | 73752 | 21.6 | No JSON block |
| product-invite | 3 | 139316 | 71390 | 24.5 | No JSON block |
| causal-cochange | 3 | 125628 | 76113 | 41.5 | Schema-invalid (`target`) |
| general-rebuttal | 3 | 134687 | 69121 | 23.4 | No JSON block |

Agent paths were role names chosen by the model, for example
`/root/critic_one`, `/root/critic_two` and `/root/arbiter`, each on
gpt-6-luna at `medium`.

## Claude Code 2.1.358

Synthetic case from `evaluation/smoke_install.py`, invoked as
`/adversarial-analysis-pro default multiagent ...` with
`--setting-sources project --strict-mcp-config --allowed-tools Read,Glob,Grep,Agent,Task`.

| Run | Model | Agents (IDs from the `Agent` tool result) | Turns | Seconds | Ledger |
| --- | --- | --- | --- | --- | --- |
| 1 | claude-sonnet-5-6 | 3, checked against the host's subagent transcripts | 8 | 58.5 | Schema-valid |
| 2 | claude-sonnet-5-6 | 3: `a8a9e3c0fc3dec777`, `aa68d78092fc3fbf7`, `aebf8949815402a72` | 19 | 52.7 | Schema-valid |
| 3 | claude-haiku-5-5 | 3: `a82e3bf9e616a499a`, `ab99b4f43a067c53f`, `a11f0199e73ce97a8` | 4 | 47.0 | Schema-invalid |

Every ledger records runtime `multiagent`, so the Native check in
`evaluation/smoke_install.py` rejects them by design.

## Limits

- Six Codex runs and three Claude Code runs; no rate is claimed.
- The Codex arm prompt asks for sub-agents explicitly, so it measures
  prompted delegation, not the skill instruction alone.
- No quality comparison with the Native arms; that belongs to calibration.
