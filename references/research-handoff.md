# Deep Research Pro handoff

Use this optional contract when a factual gap could change the verdict.
Check that an authorized host exposes the actual skill and the requested
mode. If it is absent, say so. Use authorized native retrieval if it can
answer the same question, or record the evidence gap.

## Request

Record a unique request ID, exact target revision, question, scope,
claim IDs and falsifiers, existing evidence IDs, permitted inputs and
destinations, remaining shared budget by meter and remaining call depth.
Use the smallest suitable research profile. Exclude private data
outside its approved destination. Reserve the call and any nested costs
under the shared budget before sending. A depth of zero prohibits a
handoff. The research side may never call back into Adversarial Analysis
Pro. Set remaining depth to zero on the research request.

## Response

Require the request ID and target revision, the completion status
(`complete`, `partial` or `blocked`), evidence records, unresolved
gaps and usage status by meter. Evidence records carry the research
item ID, original source, exact locator, observation and verification
status. Match the response to the open request. Map incoming evidence
IDs to ledger E IDs. Reuse evidence when source, locator and observation
match, including the source revision in the locator when available.
Preserve the source and distinguish what the evidence says from what
the reviewer infers.

Reconcile the single reservation once using either the inclusive total
or the non-overlapping breakdown. A partial response can add evidence
while leaving the question open. A blocked response requires a reason
in its gaps. Verify the evidence before adjudicating a material claim.

The optional adapter validates the handoff envelope and imports evidence
records as unverified, returning the remote verification status
separately. A host integration must perform capability discovery, tool
authorization and budget reconciliation itself. The fixtures use
synthetic responses and do not assert that Deep Research Pro ran.
