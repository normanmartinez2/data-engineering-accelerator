# Optimization report template

- Pipeline/UC/US, commit, runtime and dataset/version
- Required SLA and data volume (or unknown)
- Baseline plan, stages, shuffle bytes, partitions, duration and measurement source
- Hypothesis: bottleneck, evidence, candidate change, possible trade-offs
- Comparable benchmark: fixed input, warmups, runs, action, cache/partition policy, median and variability
- Regression: contract, counts, keys, values, replay and negative cases
- Actual measured impact or **unmeasured**; no production cost extrapolation without metrics
- Approval: business semantics, architecture, infrastructure sizing and operational risks
