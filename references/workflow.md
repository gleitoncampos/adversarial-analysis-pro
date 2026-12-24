# Workflow and execution state

Use the nine steps in SKILL.md as the analysis method. Use this state
machine to record progress and enforce the round limit. A pass can follow
this table manually.

| Phase | Required input | Output before advancing | Next phase |
| --- | --- | --- | --- |
| scope | Request and available target | Target revision, decision, permitted operations, profile, runtime and caps | decompose |
| decompose | Recorded scope | Claims, pivotal assumptions and strongest defensible case | contest |
| contest | Claims and currently open decision-relevant gaps | Objections with locators and possible falsifiers | verify |
| verify | Current round objections | Evidence, coverage, verification limits and strongest responses | arbitrate |
| arbitrate | Original evidence and responses | Disposition and rationale for each material objection | gate |
| gate | Current dispositions, coverage, caps and findings | Decision to conclude or open another round | conclude or contest |
| conclude | Final dispositions and coverage | Report, execution status and verdict | terminal |

Start at `scope` with status `pending`. Once work starts use `running`
until the report is delivered. The table permits a direct exit to
`conclude` from any running phase when essential access fails, the user
stops the run, or the remaining budget cannot support the next operation.
Retain the phase reached, consumed work, verified results, outstanding
work and reason for stopping in the report.

## Round accounting and recovery

Entering `contest` starts and counts one round, even if interrupted
before verification or arbitration. Light allows one round, Default two
and Heavy three. Apply a lower user-authorized ceiling if given. An
additional round begins only at the gate after the previous round has
been adjudicated. Continue only when a material question remains, new
work could affect the decision, and both budget and round limits permit
it. Two successive rounds without material additions end the run.

An objection discovered during verification or arbitration belongs in
the active round if it can be checked and adjudicated before the gate.
An objection discovered at the gate needs another counted round for
further investigation. Record it as unverified if limits prevent opening
that round. Preserve completed findings when tools fail. Retry within the
current phase only if a changed condition or a different authorized
method makes the retry useful and the effort remains inside the caps.

For a resumed run, follow the [checkpoint protocol](incremental-state.md) and use the saved target revision, scope and accounting.
A resumed run always starts again at scope. If a round was interrupted,
its replayed `contest` is that same round: the saved count excludes it,
so the replay charges it once. The interrupted round stays charged if the
resumed run stops before `contest`. If the target changed, re-evaluate
findings that depend on changed inputs. Reusing results within the same
authorized review preserves previous round consumption. If there is no
trustworthy record of consumed rounds, report the limitation and request a
new review scope before starting additional rounds.

## Terminal status and verdict

- `complete` means material checks for the authorized scope are done.
  Required checks may yield an inconclusive verdict when the available
  evidence cannot support a stronger conclusion.
- `partial` means useful scoped results exist and a material required
  check remains open. Record the reason and missing coverage.
- `blocked` means a prerequisite prevents work sufficient to support
  useful scoped findings. Record the missing prerequisite.

Status describes execution. Verdict describes the evidence. When a
confirmed hard constraint is already violated, preserve the contradicted-or-infeasible
verdict even if the remaining scope must end early. Record the violation
and unverified scope separately. A terminal state has no outgoing
transitions in the same trace.

The optional checker validates phase order, counts and terminal state
from a list of visited phases. It cannot establish that an evidence check
was performed or that a particular round was warranted.
