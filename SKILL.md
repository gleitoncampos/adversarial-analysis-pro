---
name: adversarial-analysis-pro
description: Stress-test ideas, decisions, plans, architectures, claims, research, products and deliverables using evidence-grounded adversarial reasoning, steelmanning, counterexamples and calibrated verdicts. Use when explicitly asked for adversarial analysis, red-team critique, premortem, assumption audit or decision stress test. Supports light, default and heavy depth.
license: MIT
metadata:
  version: '0.1.0'
  status: draft-unbenchmarked
---
# Adversarial Analysis Pro

## Invocation and scope
`skill adversarial-analysis-pro [light|default|heavy] [auto|native|multiagent] [review|decision|hypothesis|research|architecture|product|code]`
Defaults: default, auto runtime, inferred domain. Reject repeated/conflicting options. Read the selected profile in `profiles/` and `references/methods.md`; for Default and Heavy also read `templates/examples/partial-ledger.json` before answering; consult `references/evidence-and-runtime.md` and `references/domains.md` as applicable. The profile sets effort, not truth standards. Do not escalate silently. Explicit analysis is read-only unless the user separately authorizes modifications. Apply `references/authorization-and-privacy.md` before tool use, sharing or persistence. Do not run intrusive tests or send private inputs to external services without authorization.

## Procedure
Use `references/workflow.md` for phase transitions, round accounting, recovery and execution status.
1. Freeze target/version, decision, constraints, success criteria and authorized scope. Separate explicit requirements from inferred preferences. If the target is an open question, compare credible alternatives instead of inventing a thesis to attack. Record assumptions and material ambiguity. Discover actual tools, isolation and budgets; if unavailable disclose. Do not pretend to delegate.
2. Decompose into claims C, assumptions A and dependencies. Identify the load-bearing assumptions: which failure would change the decision? Distinguish factual claims, forecasts, preferences and normative judgments. Define falsifiers before investigation where feasible.
3. Build the strongest defensible interpretation of the target, including conditions under which it works, benefits, evidence and tradeoffs. Build the strongest credible alternative too. Do not invent support.
4. Select domain-relevant lenses; produce concrete objections O with locator, causal mechanism or logical counterexample, impact, conditions, evidence and possible falsifier. For plans, use premortem and second-order consequences. For competing explanations, use a diagnostic evidence matrix and sensitivity checks. Explore disconfirming as well as supporting observations; record unknowns.
5. Validate every material objection. Classify observed defect, logical counterexample, plausible risk, unverified allegation or preference. Retrieve external evidence only if needed and authorized; when available use Deep Research Pro for bounded factual gaps, not as mandatory dependency. Distinguish independent evidence from repeated claims. Check source/version/locator/entailment. Never treat search snippets as verified evidence. Do not confuse imagined scenarios with observed events.
6. Follow `references/arbitration.md`. Give the strongest evidence-based response to each objection. An independent arbiter when genuinely available evaluates the evidence and rebuttals, not rhetorical strength or vote counts. Retain rejected, duplicate and unresolved objections with reasons. No quota of defects; a robust target can pass. A fresh reviewer receives the original request, target and scope, not previous conclusions before its initial review. Native phases are internal self-review.
7. Apply severity and confidence separately. Use the rubric in `references/methods.md`. Rank by decision impact and evidence, not number of reviewers. A verified hard-constraint violation cannot be averaged away. No aggregate numeric score by default. A material unknown can block a confident recommendation without proving a defect.
8. Follow `references/escalation.md` and close only decision-relevant gaps within selected profile and budget. For large targets, follow `references/coverage.md`; recheck whether the conclusion changes. Stop on sufficient evidence, saturation (two successive passes with no material additions), profile round cap, access restriction or budget cap. Do not rerun for cosmetic issues. Do not recursively invoke research/review workflows.
9. Apply `references/verdict-gates.md` and deliver a verdict: robust within scope / viable with conditions / materially compromised / contradicted or infeasible / inconclusive. Include strong points, prioritized findings, surviving and rejected objections, alternatives, remaining unknowns, suggested validation or remediation and evidence that would change the verdict. Report actual runtime, limits, rounds, sources and measured/estimated/unknown consumption. Use `templates/report.md`. For Default and Heavy, end the reply with exactly one fenced `json` block holding the ledger: start from `templates/ledger.json` and give every record the shape used in `templates/examples/partial-ledger.json` (`target` and `verdict` are objects, not text; `kind` is `ledger`; IDs resolve). Set `profile`, `runtime`, `state` and `verdict` from the actual run, not from the example. See `references/data-contracts.md`. Keep execution state and evidence-based verdict in their own fields. Mark the run partial when an authorized material check remains unfinished. A completed artifact-only review can be inconclusive if the available evidence cannot support a stronger verdict. Never claim a passed check means absence of all defects.

## Quality gates
- Trace every material assertion and objection to supplied artifact, explicit reasoning or verified external evidence.
- No invented citations, forced balance, fake independent agents, unsupported probability estimates or automatic paid operations.
- Check all user constraints, distinguish baseline defects from new ones, and acknowledge tradeoffs and alternative explanations.
- Verdict must follow evidence; no severity inflation, no automatic edits, no loop beyond cap.
- In Heavy, include argument dependencies, sensitivity and remaining coverage gaps; mark nonapplicable methods rather than fabricate inputs.
