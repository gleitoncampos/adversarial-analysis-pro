# Headless evaluation starter

The corpus contains sixty synthetic cases across six families, with
five calibration and five evaluation cases per family.
Calibration and evaluation contain different cases. The expected fields
are for scoring only. The runner sends the artifact and the common task,
never the expected fields. Keep the regression pilot from #20 as a
separate historical reference.

Run with Python 3.12 or newer and a Codex app-server that supports
structured skill input, using existing authorized authentication:

```sh
python3 evaluation/run.py \
  --revision HEAD --model MODEL --split calibration \
  --case capacity-clean --arm baseline --arm default \
  --output /path/to/approved/private/results.jsonl
```

Replace MODEL with the exact model identifier. Omit the case filter to
run the complete split. Repeat `--model` or use `--repetitions` only
within the authorization for the run. Specify `--skill-source` to use
another Git repository. The runner builds the same candidate archive used by the packaging
command from the pinned commit, installs it and verifies discovery before starting a fresh
read-only thread for each result. Use synthetic artifacts and an
approved private output location. The runner creates a new output file
and retains failures with their error and elapsed time. A missing usage
event yields a null value. Failed turns cause a nonzero exit and stay
outside behavioral scoring.

### Claude Code harness

Add `--harness claude-code` to run every attempt in a fresh headless
Claude Code session (`claude -p` with stream JSON) instead of the Codex
app-server, using the signed-in Claude Code account. Each session runs
with `--restricted`, which confines `Read`, `Glob` and `Grep` to the case
workspace and also skips user, project and local settings, so no user
plugins, hooks, MCP servers or `CLAUDE.md` load. Tools are limited to
`Read`, `Glob` and `Grep` (plus `Agent` for the `multiagent` arm). For
skill arms the runner installs the same archive as a local plugin under
the workspace's `.claude/plugin/` and passes it with `--plugin-dir`;
`--restricted` does not discover `.claude/skills/`. The skill is then
namespaced, and skill arms start with
`/adversarial-analysis-pro:adversarial-analysis-pro`, the counterpart of
the Codex structured skill input. The session init event is required:
without it the attempt fails. The skill must be listed there for skill
arms and absent otherwise, and `apiKeySource` must be `none`. The runner
removes `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and the Bedrock,
Vertex and Foundry switches from the child environment, so a session
never bills an API key. Rows record `host_session` (skill, tool, plugin
and MCP server names, API key source, permission mode, extra
directories) and `tool_calls` (tool name, parent tool use ID and the
path, pattern or sub-agent type inputs, never file contents). Arms,
prompts and the remaining row fields are the same as on Codex. The
harness enters the plan identity, and the host is recorded as
`claude-code VERSION`.

Usage differs from Codex in three ways. `totalTokens` adds input, cache
creation, cached input and output tokens, so cached input counts as on
Codex. `--token-ceiling` stops the session once streamed usage, parent
and sub-agent messages together, exceeds the ceiling, and the total from
the final result is checked again after the session ends. Sub-agent usage is
reported only as one aggregate, `agent_token_usage.subagents`. Agent
records keep the host task ID, tool use ID, sub-agent type and status from
`task_started` and `task_notification` events, never prompts or agent
text. Built-in Claude Code skills remain listed in the session.

The baseline receives the same artifact. The comparison arm adds one
simple review-and-rebuttal instruction as a separate control. Report
that comparison as observational unless the harness actually enforces
equivalent resource limits. A timeout is not a token or cost cap. Use the
same measured host, model revision and runtime across arms. The
`multiagent` arm installs the same skill, requests Default Multiagent and
asks for the critics and arbiter to run as sub-agents on a persistent
thread (Codex cannot spawn them from ephemeral threads), while still forbidding file edits and external
sources. Its rows record runtime `multiagent` and an `agents` list built
only from protocol `subAgentActivity` and `collabAgentToolCall` items,
never from answer text. Sub-agent usage is kept in `agent_token_usage`
by thread. Score it separately from the Native arms.

`--effort VALUE` sends that reasoning effort with every turn. Use a value
the model advertises, for example `low`, `medium`, `high`, `xhigh` or
`max`. `--token-ceiling N` interrupts a turn once the observed cumulative
tokens of the thread and its spawned sub-agents exceed `N`, and retains the
row with status `budget_exceeded`, the answer so far, usage and an error.
The check runs on each usage update, after the fact, so a row can
overshoot by one update. Both values apply to every arm and enter the plan
identity and each row. A `budget_exceeded` row counts as a failure in run
summaries and stays out of grading.

For blinded review, separate answer identifiers from arm names. Use
the frozen expected verdict and findings to score correct verdicts,
material recall, false positives, traceability and severity where
applicable. Review confidence and coverage separately. Include
inconclusive outputs and report execution failures separately. Compare
latency and tokens only for rows with observed values. Fix thresholds,
repetitions, disagreement rules and the budget protocol before
evaluating the held-out split. The corpus includes clean cases with no planted material defect. Results on these cases alone cannot establish general superiority.

To aggregate adjudications, give each review row `case_id`, `model`,
`arm`, `repetition` and `split` from the run, plus `observed_verdict`,
`verdict_correct`, and nonnegative `true_positives`, `false_positives`
and `false_negatives`. For `severity`, `confidence`, `traceability`
and `coverage`, supply `[checks_passed, checks_performed]`. A zero
denominator reports null. Run `python3 evaluation/score.py runs.jsonl
adjudications.jsonl`. Tokens remain separate from any measured costs
added with a provider and unit. The scorer uses actual observed token
rows for its efficiency metric and keeps failed or unscored rows visible.
Each summary also reports false positives per scored row, the mean of
those observed token totals, and `by_family` and `by_repetition` counts
of scored rows, correct verdicts, true and false positives and false
negatives, so small strata stay visible. Summaries never pool rows with
a different `token_ceiling` or `effort`.

## Blinded adjudication and matched summaries

Generate a review packet and a separate mapping in approved private storage:

```sh
python3 -m evaluation.adjudicate prepare runs.jsonl evaluation/cases.json packet.jsonl key.jsonl
```

Give graders only the packet. Order is shuffled. The packet excludes arm,
host, model, timing and usage metadata. A candidate can still disclose
its method in the answer, which limits blinding. Complete one
adjudication per `review_id` using the scoring fields above. If multiple
graders disagree, record the adjudicated result once. Keep failed turns
out of the grading packet and visible in run counts. A new runner
records a digest of each exact case and answer key to detect changes
before grading.

Map reviews back to the run records and request matched summaries:

```sh
python3 -m evaluation.adjudicate unblind blinded-reviews.jsonl key.jsonl reviews.jsonl
python3 evaluation/score.py runs.jsonl reviews.jsonl --paired comparison
```

Each pair must share batch, split, case definition, requested and
selected model, host, runtime and repetition, plus the same
`token_ceiling` and `effort`, so a comparison under unequal budgets stays
unmatched. Skill revisions are
reported separately. A candidate without a completed and adjudicated
comparator remains unmatched. Legacy runs without pairing metadata
are retained in summary counts. Matched summaries are observational.
Host-enforced token or cost ceilings have to be verified independently.

## Clean installation check

Validate discovery of a named revision or the exact release ZIP:

```sh
python3 -m evaluation.smoke_install --revision COMMIT
python3 -m evaluation.smoke_install --archive candidate.zip
```

Both commands verify the package, install it into an isolated project and
ask the local Codex app-server to confirm the enabled entry point. The
default performs discovery without invoking a model. Output includes the
ZIP digest, host version and explicit invocation status.

To check end-to-end delivery of a Default Native JSON ledger for a
candidate using the versioned contract, install the optional validation
dependencies and add `--invoke-model MODEL` with an authorized model.
This makes one model turn using a fixed synthetic case and validates the
expected outcome and its evidence references. Discovery-only success
and failure to invoke remain distinct from passing the live check.

With `--harness claude-code`, the same check installs the archive into a
clean Claude Code project and runs the case in a headless session. Claude
Code lists skills only in the init event of a model session, so this
harness requires `--invoke-model` and reports discovery from that session:

```sh
python3 -m evaluation.smoke_install --harness claude-code --archive candidate.zip --invoke-model MODEL --timeout 600
```

## Workload preflight

Preview the full workload before running it:

```sh
python3 evaluation/run.py --revision COMMIT --model MODEL --split calibration \
  --arm baseline --arm default --max-attempts 60 --plan-only
```

Preflight returns the exact case digests, archive digest, arm/model
selection, repetitions and attempt count without starting Codex. Reuse
the same arguments with `--output` instead of `--plan-only` to execute
that plan. The optional `--max-attempts` refuses an over-limit workload
before any model launch. It counts submitted benchmark attempts, with
no estimate of underlying provider calls, tokens or cost. Choose
`--stop-on-failure` to retain the first failed attempt and skip the
remainder. Each result records the plan identity, ordinal and total
planned attempts. Set `source_group` for related cases and keep every
variant within one split.

To resume an interrupted batch, reuse the same plan arguments and host,
pass `--resume-from previous.jsonl`, and choose a new `--output`. The
runner validates the recorded prefix, retains its batch and run IDs, and
submits only unrecorded attempts. Previous failures remain in the output
and still cause a nonzero final exit. Use a new batch for a deliberate
retest of those failures. A truncated or incompatible input is refused
before launching a model.
