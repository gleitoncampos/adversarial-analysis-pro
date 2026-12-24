# Code

- Identify the requested behavior, entry points, changed invariants and baseline revision.
- Walk a normal input, boundary input and failure path through existing code and tests.
- Separate introduced changes from pre-existing issues and distinguish observed errors from plausible risks.
- Check state consistency for retries, partial failures and concurrent valid operations when relevant.

Example: a retry can create a duplicate record when neither the caller nor the service enforces idempotency. Trace the paths to the write and its deduplication key.

Limit: prefer static reasoning and existing authorized tests. Report gaps in validation without asserting that unexecuted behavior was observed.
