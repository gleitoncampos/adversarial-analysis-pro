# Compatibility evidence and candidate packaging

## Current observations

Each row installs the verified archive of the named revision into an
empty project and runs the fixed synthetic Default Native case from
`evaluation/smoke_install.py`. A row claims only what it observed.
Raw answers for `ed1dc9e` are in `evaluation/results/`.

| Host | Version | Revision and installed path | Command | Model | Discovery and loading | Default ledger | Limitations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Codex CLI app-server | 0.178.0 | `222d9c7`, `.agents/skills/adversarial-analysis-pro/` | as below | gpt-6-luna (5 turns), gpt-5.6-luna (5) | Listed and acknowledged in 10 of 10 | Valid in 3 of 5 (gpt-6-luna) and 4 of 5 (gpt-5.6-luna) | One synthetic case. Source repository: `evaluation/results/codex-native-222d9c7/`. |
| Codex CLI app-server | 0.178.0 | `ed1dc9e`, `.agents/skills/adversarial-analysis-pro/` | `python3 -m evaluation.smoke_install --revision COMMIT --invoke-model MODEL` | gpt-6-luna (3 turns), gpt-5.6-luna (1) | `skills/list` lists the skill; explicit `skill` input acknowledged | Missing or schema-invalid in 4 of 4 | ChatGPT accounts reject gpt-6.2-sol. Source repository: `evaluation/results/codex-native-ed1dc9e/`. |
| Claude Code | 2.1.358 | `ed1dc9e`, `.claude/skills/adversarial-analysis-pro/` | `claude -p "/adversarial-analysis-pro PROMPT" --setting-sources project --strict-mcp-config --allowed-tools Read,Glob,Grep` | claude-sonnet-5-6 | Listed at session start; read 13 packaged files | Valid | One turn. Unconfined: file tools could read outside the project. |
| Claude Code | 2.1.358 | same | same | claude-haiku-5-5 | Listed at session start; no packaged file read | Schema-invalid | One turn. Unconfined, as above. |
| Claude Code | 2.1.358 | `58f16e8`, local plugin at `.claude/plugin/`, invoked as `/adversarial-analysis-pro:adversarial-analysis-pro` | `python3 -m evaluation.smoke_install --harness claude-code --revision COMMIT --invoke-model MODEL` (adds `--restricted --plugin-dir`) | claude-sonnet-5-6, claude-haiku-5-5 | Listed in the session init event for both | Valid (sonnet); schema-invalid (haiku) | One turn per model; file tools confined to the workspace. The packaged files match `f03b7c3` except this file (+3/-1). Source repository: `evaluation/results/claude-code-58f16e8/`. |
| Claude Code headless runner | 2.1.358 | `2bd3416`, installed as the row above | `python evaluation/run.py --harness claude-code --arm baseline --arm comparison --arm default` | claude-haiku-5-5 (30 cases), claude-sonnet-5-6 (12) | Listed in 42 of 42 Default sessions, absent from 84 of 84 control sessions; 0 of 339 tool calls outside the workspace | Not checked; blind-graded verdicts and findings instead | Calibration split only; no threshold applied. Replaces the confined `58f16e8` run; the unconfined `f9d7b3d` run is invalid. Source repository: `evaluation/results/claude-code-2bd3416/`. |
| Kiro CLI | 2.34.0 | `ed1dc9e`, `.kiro/skills/adversarial-analysis-pro/` plus a local agent with `"resources": ["skill://.kiro/skills/**/SKILL.md"]` | `kiro-cli chat --no-interactive --agent AGENT --model MODEL PROMPT` | claude-haiku-4.5, claude-sonnet-4.5 | Not listed without the agent resource; listed and loaded through `disclose_context` with it | Missing (haiku), schema-invalid (sonnet) | User-level steering and skills still load, so the session is not fully clean. |
| Codex CLI app-server | 0.172.0-alpha.2 | `853795d`, `.agents/skills/adversarial-analysis-pro/` | as above | n/a | `skills/list` discovers the pinned skill | Not reached | CLI proxy returned HTTP 403 and the app-server probe timed out. |
| Codex managed collaboration | Exact backend build unavailable | `853795d` and `bf7a93e`, skill read manually in fresh threads | n/a | GPT-6.2 Sol | Manual reading only | Valid in 4 of 4 for `bf7a93e` | Native loader untested on this path. |
| ChatGPT web | Untested | Untested | n/a | n/a | Untested | Untested | No run recorded. |
| Multiagent runtime, Codex CLI app-server | 0.178.0 | `92740be`, `.agents/skills/adversarial-analysis-pro/` | `python3 -m evaluation.run --arm multiagent` (persistent thread) | gpt-6-luna | 3 sub-agents (2 critics, arbiter) in 6 of 6 runs, from `subAgentActivity` items | Schema-invalid in 2, missing in 4 | Ephemeral threads cannot spawn (0 of 9). Source repository: `evaluation/results/multiagent-92740be/`. |
| Multiagent runtime, Claude Code | 2.1.358 | `92740be`, `.claude/skills/adversarial-analysis-pro/` | as the Claude Code row, adding `Agent,Task` to `--allowed-tools` | claude-sonnet-5-6 (2), claude-haiku-5-5 (1) | 3 `Agent` calls per run with host agent IDs | Valid (sonnet, 2 of 2), schema-invalid (haiku) | Three runs only. Unconfined, as the `ed1dc9e` Claude Code rows. |

Ledger compliance depends on the model more than on the host. Before
`222d9c7`, the only valid live ledgers came from claude-sonnet-5-6 and
GPT-6.2 Sol; from `222d9c7`, both ChatGPT-account models also deliver
valid ledgers in most runs. Every model returned the expected verdict
for the synthetic case, except one gpt-5.6-luna run at `222d9c7`.

The Google Drive loader and manifest are not part of the supported
installation paths. This package does not update them.

## Candidate archive

From the repository, build the archive for the exact candidate commit
and expected skill version:

```sh
python3 tools/package_skill.py --revision COMMIT --version VERSION --output candidate.zip
```

The package contains the committed skill files without evaluation
artifacts. The script checks package layout, essential assets, skill
name and version and prints a digest. Preserve the candidate and digest.
Install this ZIP into a clean skill directory supported by the host,
then verify discovery and run a full synthetic Default Native case.
The headless runner, on Codex or Claude Code, builds and installs the same candidate archive
from the specified commit. Record command, host and model
versions, raw outputs, referenced files and failures. Only claim support
for the host and workflow observed. Use the same validated candidate for
publication.

The optional Python validators and evaluation runner execute from the
repository. They are excluded from the installed skill. Reviewers can
follow the packaged Markdown instructions without them.


## Deterministic checks on pull requests

The repository workflow runs the contract suite and verifies the ZIP
from the checked-out revision. It does not use model credentials or
execute a behavioral review. Reproduce the contract suite locally with
Python 3.12 and the source checkout:

```sh
python3 -m pip install -r requirements-validation.txt
python3 -m unittest discover -s tests/contracts -v
```
