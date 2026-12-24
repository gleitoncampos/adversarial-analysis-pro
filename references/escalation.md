# Escalation policy

Set policy at scope. Default to manual if the user specifies no policy.
Record the selected depth, any requested isolation and the authorization
for additional tools, rounds and cost. An uncertain allegation stays
unverified unless new evidence supports it.

| Policy | Authorized response to a material gap |
| --- | --- |
| Manual | Finish the chosen profile as authorized. If a required check needs more depth, report the useful partial result or blocker and suggest the smallest next action. Change depth only with explicit approval. |
| Adaptive | Choose among relevant checks within the selected profile and the existing authorization. Ask or stop before changing depth or permissions. |
| Autonomous | Choose additional authorized depth only if the user supplied an upper profile and the budget guard admits the operation. Find the smallest sufficient change. |

At the workflow gate, continue only if a remaining question could change
the verdict and the proposed check can resolve it. Use the budget rules
before opening a round. A change of depth never resets consumed rounds
or budget. If the next operation is unavailable, record the reason and
stop with the execution status from the workflow.

An explicit request for genuinely isolated analysis requires actual
isolated contexts. If unavailable, disclose that blocker. Label any
useful authorized work partial and describe the unmet requirement.
Native execution is permitted when explicitly selected or when the user
approved fallback. It never fulfills required isolation.

Example: Light identifies a material gap in validation of a dependency.
In manual mode, report the gap and the missing check. In adaptive mode,
use an authorized in-profile check if a round and budget remain. In
autonomous mode, move to Default only if within the explicit depth
ceiling and budget. In each case any already demonstrated violation
still controls the verdict under the decision table.
