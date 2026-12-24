# Checkpoint and incremental review

A checkpoint identifies the authorized review, target revision and scope.
Record the selected profile, execution phase, consumed rounds and
remaining authorized budget by meter. Inventory each unit with a stable
ID, revision, completion state and dependencies. Store only fields allowed
by the review's retention and masking plan. Keep raw sources and model
output outside the checkpoint by default.

For an interrupted review with the same target revision and scope, reuse
finished units whose saved revisions match. Continue at the first pending
unit. Start from the saved accounting and charge any additional review
round when it enters contest. If no compatible checkpoint is available,
report that there is no confirmed prior accounting. Do not assume the
whole authorized budget remains.

For a new target revision, compare unit revisions. Mark changed, removed
or newly introduced units and dependent conclusions for review. Old
observations remain bound to their original revision. To reuse a result
in the new review, verify the locator, source revision and applicability
and create a new record. Changing the authorized scope invalidates
automatic reuse. Review any changed cross-unit relation even when the
individual source units are unchanged.

Use the approved private location and access controls from the privacy
policy. Mask identifying details before passing state to the optional
checkpoint writer. Keep the inventory of files and their retention
deadline with the authorization record. When deleting a checkpoint,
remove only the selected review's known checkpoint and verify absence.
The optional writer serializes approved metadata and replaces a prior
checkpoint atomically. It provides no exclusive distributed lock.
