---
name: optimize-spark-job
description: Investigate Spark execution and propose measured optimizations without changing approved semantics.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# optimize-spark-job

**Role / stage:**
- Responsible: `data-engineer`.
- Supporting/review: data-architect, cloud-infrastructure, qa-engineer.
- Stage: G4/G5 optional after correctness.

**Inputs:** Approved UC/PL/US, code, volume, profiling, SLA, execution plan and metrics when available, baseline test suite.

Functional baseline established. Performance work must be authorized; no paid cloud runs, sizing or format change without approval.

## Execute
1. Document current data volume, runtime, partition count, physical/logical plans (`explain`), Spark metrics, storage format, job configuration and observed bottleneck; if absent mark unmeasured.
2. Review shuffle, skew, join strategy/broadcast, AQE, partition pruning, predicate pushdown, column pruning, UDFs, repeated scans/actions, caching, small files, compaction and skewed partitions. Avoid unbounded driver operations.
3. Propose alternatives with risks, expected (not measured) impact, cost/sizing considerations and regression plan. Do not change data semantics, partitioning contracts, workers, SLA, or storage format without approval.
4. For authorized local experiments use `benchmark(action, warmups=1, runs=3)` with a materializing action, identical data, environment, cache and partition conditions. Compare durations and outputs; document variance and lack of production representativeness.
5. Run independent regression tests and reconcile data before/after. Record actual measured results only; if environment is blocked, report exact limitation. Seek human approval for architecture and sizing changes.

**Outputs / checks:** docs/project/increments/<INC-ID>/performance/<pipeline>-optimization.md; optional local benchmark evidence and scoped code changes after approval.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Practical reference](references/practice.md). [Technical patterns](references/technical-patterns.md).
