# Architecture

- Trace requests and data through components, shared dependencies and trust boundaries.
- Compare peak demand with the tightest resource and its safe operating limit.
- For availability claims, remove one failure domain at a time and test the remaining capacity and recovery sequence against the stated objectives.
- Inspect backpressure, retry limits and recovery dependencies when load or cascades could change the verdict.

Example: duplicated workers still share a queue. Trace both paths and check which requirements fail when the shared queue is unavailable.

Limit: qualitative or static review cannot establish production throughput. Report missing workload figures, thresholds and recovery measurements.
