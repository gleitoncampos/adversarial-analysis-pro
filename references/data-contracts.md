# Data contracts

Contract version 1.0.0 is independent of the skill release. The
[JSON Schema](../schemas/analysis-v1.schema.json) describes two documents.
A ledger contains the working records and an execution state. A report
contains the findings, evidence, execution state and verdict for delivery.
The Markdown report remains available for readers.

Version 1.0.0 is a draft until the first merge into `main`. It has no tag
or release, so changes before that merge keep the version.

Use stable IDs within a document. Prefix claims with C, assumptions with A,
evidence with E, hypotheses with H and objections with O. Graph nodes use
these IDs, which must resolve to a record in the ledger, or a G ID for
additional nodes. An edge must refer to declared graph nodes. A duplicate
objection points through `duplicate_of` to a chain that ends at an original. Evidence references resolve in the same document. Include the
referenced evidence when exporting a report. An empty evidence list is
appropriate for an unverified item, with its uncertainty explained.

Execution state records how far the run got. Verdict records what the
evidence supports inside the given scope. The example
[partial ledger](../templates/examples/partial-ledger.json) and
[partial report](../templates/examples/partial-report.json) show a partial
execution with a verified constraint violation and an adverse verdict.
Complete and partial ledgers require the target, actual runtime and
verdict. A blocked report can omit the target or verdict when a
prerequisite prevents determining them. Close terminal records in the
conclude phase and record a reason for partial or blocked outcomes.
Number consumed rounds from 1 within the profile cap. Graph nodes using
C, A, E, H or O IDs must identify ledger records. Use G IDs for additional
nodes.

## Manual and optional validation

Without Python, fill in the JSON ledger by following the example, check
every ID and reference, and deliver the findings using the Markdown report.
Keep the ledger as its own JSON document for Default and Heavy. In
read-only chat, deliver it as one fenced JSON block separate from the
narrative. Write a JSON file only when the user authorizes the output path.

The optional validator is available from the source checkout. With Python
and `jsonschema` installed, run from the checkout root:

```sh
python3 tools/validate_analysis.py templates/ledger.json
python3 -m unittest discover -s tests/contracts
```

The schema checks record shape. The optional validator also checks ID
uniqueness and reference integrity. Evidence quality and correctness of
the reasoning require review.

## Migration from the v0.1.0 template

Keep old ledgers intact. Start a new copy from the v1 template and add
`schema_version` and `kind` if constructing the document manually. Map the
old `status` to `state.status`. Set `state.phase` and `state.reason` from
the actual run. Assign stable IDs to records, map each confirmed link to
its new ID and populate the arbitration and verdict from recorded
evidence. If the old record lacks a required fact, recover it from the
original run before claiming compatibility. The older template did not
define the structure of its populated arrays, so migration requires
inspection.
