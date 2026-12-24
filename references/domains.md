# Domain lenses
Select the lenses that could actually change the decision; omit irrelevant ones.
- General arguments: logic, evidence, scope, implicit assumptions, counterexamples, alternative interpretations.
- Decisions/business: objectives, incentives, opportunity cost, baseline/status quo, feasibility, reversibility, downside and stakeholder impact.
- Plans: requirements coverage, sequencing, dependencies, resources, deadlines, contingencies, overengineering and premortem.
- Architecture/code: correctness, reliability, resource limits, scalability, operability, maintainability, security/privacy and cost; distinguish pre-existing from introduced issues. Static review only unless explicit authorized tests. No exploit execution against real systems.
- Scientific/research: design, sampling, confounding, causal inference, measurement, statistical uncertainty, replication, external validity, citations and selection bias.
- Product/course/vendor: advertised claims vs demonstrated evidence, depth, omissions, alternatives, recurring costs, lock-in, support, incentives and freshness; use comparable units and conditions.
- Legal/medical/financial: applicable jurisdiction/date, qualified sources, uncertainty and professional review where necessary; no definitive professional assurances.

## Routing

Honor an explicit invocation mode before inferring one. Route
`architecture`, `code`, `decision`, `product` and `research` to
their corresponding files under `references/domains/`. Route
`hypothesis` to research with a rival-explanation focus. Route `review`
to general, unless the user identifies a specialized domain or the
decision clearly calls for one. With no explicit mode, use the strongest
evidence in the request, or general if the domain is unclear.

| Decision question | Applicable method |
| --- | --- |
| Could the system fail a hard constraint under load or loss? | Capacity check, dependency trace, recovery scenario |
| Does implementation preserve the expected behavior? | Entry-point trace, boundary case, counterexample |
| Which alternative meets explicit criteria? | Status quo comparison, constraint elimination, sensitivity |
| Can the intended user complete the workflow? | Task walkthrough and evidence check |
| Which explanation accounts for the observations? | Rival hypotheses and discriminating evidence |

Load the selected module on demand. Add another module only when a
material cross-domain question requires it. Record the decision reason
for omitting an irrelevant method. Runtime selection is separate from
domain routing and the explicit isolation requirement still applies.
