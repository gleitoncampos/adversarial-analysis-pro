# Budget and context

Record the authorized caps before initiating operations. A meter is a
provider and unit pair, such as provider A input tokens, provider A
credits or provider B requests. Use the same meter definitions throughout
the run. Keep units separate and record the phase and purpose of each
operation. Divide the authorized allowance by phase only where a phase
limit is useful. A phase limit never increases the overall cap.

For each operation, reserve a conservative upper bound against each
applicable strict meter and the phase allowance. Include in-flight
reservations in the balance. An unaffected meter has a zero bound only
when the operation cannot consume it. Skip an operation when a strict
meter has an unknown bound, and record the consequence for coverage.

Reconcile measured charges with the hold when usage arrives. Keep the
full hold if usage stays unknown or is only estimated, using the greater
amount if the estimate exceeds it. Record measured, estimated or unknown
status separately. Record any bound exceeded as an incident and stop new
operations pending review. A failed or cancelled call may consume usage,
so reconcile its receipts or keep its hold.

Nested calls draw from the same budget. Set a maximum authorized depth
before dispatch. The default depth is zero. Give an authorized child an
explicit allowance from the shared budget and charge each operation once.
If the host reports a parent total including child costs, use the total
for reconciliation or use the individual breakdown. Keep enough capacity
to adjudicate and report findings before starting another expensive pass.

Share the target revision, scope, original excerpts and their locators,
required context and record IDs. Include prerequisites and relevant
cross-references for each excerpt. Reuse verified records across phases
unless the source or interpretation changed. Log material omissions in
coverage and expand an excerpt only when its surrounding context could
change an adjudication. Some reviewers may need the full target.

The optional `tools/budget.py` checker models these reservations for a
single process. Native reviewers can follow the same accounting manually.
A caller must supply reliable bounds and actual costs. Provider spend
limits and the authorized tool scope still apply.
