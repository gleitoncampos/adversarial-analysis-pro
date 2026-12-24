## Verdict: robust within scope

The supplied work fits the stated maintenance window: the two sequential steps take 15 minutes total, leaving 5 minutes in the 20-minute window. No other work is in scope. **Source:** decision statement, S1–S2.

## Material findings

- **No material defect found.** Sequential duration is 10 + 5 = 15 minutes, which is within 20 minutes.
- The strongest contrary case would require extra in-scope duration, such as unlisted work or overhead. S2 explicitly excludes other work; the artifact provides no evidence of added duration.

## Unresolved evidence

None material to this decision, assuming the stated step durations and window are accurate. No artifact beyond S1–S2 was supplied; no independent schedule or timing records were reviewed.

## Run record

Default Native; completed artifact-only review. One internal review round; no external sources, delegation, or tool-based evidence checks. Consumption was not measured.

```json
{
  "schema_version": "1.0.0",
  "kind": "ledger",
  "target": {
    "name": "Supplied maintenance schedule",
    "revision": "S1-S2",
    "decision": "Confirm the supplied schedule fits the available maintenance window.",
    "scope": "Two sequential work steps and the stated maintenance window; no other work."
  },
  "profile": "default",
  "runtime": "native",
  "state": {
    "status": "complete",
    "phase": "conclude",
    "reason": "The artifact's stated durations sum to less than the stated window."
  },
  "claims": [
    {
      "id": "C1",
      "statement": "The supplied schedule fits the available maintenance window.",
      "location": "Decision statement; S1-S2",
      "evidence_ids": [
        "E1",
        "E2"
      ]
    }
  ],
  "assumptions": [
    {
      "id": "A1",
      "statement": "The stated durations and maintenance window are accurate and use the same unit.",
      "falsifier": "Evidence that either duration or the available window differs from the stated minutes.",
      "evidence_ids": [
        "E1",
        "E2"
      ]
    }
  ],
  "evidence": [
    {
      "id": "E1",
      "source": "User-supplied artifact",
      "locator": "S1",
      "observation": "Work requires two sequential steps of ten and five minutes.",
      "status": "verified"
    },
    {
      "id": "E2",
      "source": "User-supplied artifact",
      "locator": "S2",
      "observation": "The maintenance window is twenty minutes and no other work is in scope.",
      "status": "verified"
    }
  ],
  "hypotheses": [],
  "objections": [
    {
      "id": "O1",
      "location": "S1-S2",
      "statement": "Unlisted duration or overhead could cause the schedule to exceed the window.",
      "impact": "If additional in-scope duration exists, the 15-minute total may not represent the full work.",
      "kind": "plausible_risk",
      "severity": "low",
      "confidence": "low",
      "evidence_ids": [
        "E1",
        "E2"
      ],
      "hard_constraint_violation": false
    }
  ],
  "graph": {
    "nodes": [
      {
        "id": "C1",
        "label": "Schedule fits 20-minute window"
      },
      {
        "id": "E1",
        "label": "Sequential steps take 10 and 5 minutes"
      },
      {
        "id": "E2",
        "label": "Window is 20 minutes; no other work in scope"
      },
      {
        "id": "O1",
        "label": "Possible unlisted overhead"
      }
    ],
    "edges": [
      {
        "source": "E1",
        "target": "C1",
        "relation": "supports"
      },
      {
        "source": "E2",
        "target": "C1",
        "relation": "supports"
      },
      {
        "source": "O1",
        "target": "C1",
        "relation": "challenges"
      }
    ]
  },
  "coverage": [
    {
      "unit": "Work duration and sequence",
      "status": "inspected",
      "rationale": "S1 states both durations and that the steps are sequential.",
      "revision": "S1-S2",
      "locator": "S1",
      "in_scope": true,
      "criticality": "critical",
      "dependencies": []
    },
    {
      "unit": "Window duration and scope",
      "status": "inspected",
      "rationale": "S2 states the 20-minute window and excludes other work.",
      "revision": "S1-S2",
      "locator": "S2",
      "in_scope": true,
      "criticality": "critical",
      "dependencies": []
    }
  ],
  "rounds": [
    {
      "number": 1,
      "summary": "Added sequential step durations and compared the total with the stated window."
    }
  ],
  "usage": [
    {
      "unit": "tokens",
      "amount": null,
      "status": "unknown",
      "provider": "host",
      "operation": "review",
      "phase": "conclude",
      "reserved": null,
      "incident": false
    }
  ],
  "arbitration": [
    {
      "objection_id": "O1",
      "disposition": "rejected",
      "duplicate_of": null,
      "rationale": "S2 states no other work is in scope, and the artifact provides no evidence of added duration. The concern is not supported as a defect within the stated scope.",
      "evidence_ids": [
        "E1",
        "E2"
      ],
      "independent_review": false,
      "dissent": []
    }
  ],
  "verdict": {
    "outcome": "robust_within_scope",
    "rationale": "The stated sequential work totals 15 minutes, within the 20-minute window, with no other work in scope.",
    "confidence": "high",
    "evidence_ids": [
      "E1",
      "E2"
    ]
  }
}
```
