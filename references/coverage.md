# Coverage for large targets

Freeze the target revision. Inventory the decision-relevant units with
stable names, locators, revisions, required scope, priority and known
dependencies. Units can be sections, components, interfaces or datasets.
Mark potentially relevant units where the inventory is incomplete.

Start with all units tied to hard constraints or pivotal claims. Inspect
their dependencies across unit boundaries before moving to lower-risk
units. Include shared resources and integration points. When inspecting
a unit, retain the revision and locators used. Reuse an existing entry
for the same unit and revision. Include both the portions inspected and
any material portions omitted.

An inventory may show more work than the budget permits. Stop when the
authorized budget or profile limit is reached. List in-scope units that
remain partial or uninspected, and label the decision scope supported
by the evidence. A partial map cannot support blanket approval. Findings
already verified about a hard constraint remain valid in their scope.

Example: the opening section of a rollout describes independent
services. A quota appendix contains the shared quota used by both.
Follow the services' recorded quota dependencies to the appendix.
Compare combined demand against that quota before approving the rollout.

The optional coverage checker checks dependency references, returns an
inspection plan for critical units and reports gaps. The reviewer
determines which dependencies and units belong in the inventory.
