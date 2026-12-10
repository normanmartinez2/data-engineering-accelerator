---
name: optimize-spark-job
description: Investigate Spark execution and propose measured optimizations without changing approved semantics.
---
# optimize-spark-job

## Purpose and invocation
Investigate Spark execution and propose measured optimizations without changing approved semantics. Invoke when the selected activity is needed, not as an unconditional stage action.

## Ownership and stage
- Responsible: `data-engineer`.
- Supporting/review: data-architect, cloud-infrastructure, qa-engineer.
- Stage: G4/G5 optional after correctness.

## Inputs and preconditions
Approved UC/PL/US, code, volume, profiling, SLA, execution plan and metrics when available, baseline test suite.

Functional baseline established. Performance work must be authorized; no paid cloud runs, sizing or format change without approval.
Read `AGENTS.md`, applicable scoped instructions, `docs/agentic/agentic-sdlc-playbook.md`, `artifact-catalog.md` and the active workpack. Treat example requirements as synthetic.

## Procedure
1. Document current data volume, runtime, partition count, physical/logical plans (`explain`), Spark metrics, storage format, job configuration and observed bottleneck; if absent mark unmeasured.
2. Review shuffle, skew, join strategy/broadcast, AQE, partition pruning, predicate pushdown, column pruning, UDFs, repeated scans/actions, caching, small files, compaction and skewed partitions. Avoid unbounded driver operations.
3. Propose alternatives with risks, expected (not measured) impact, cost/sizing considerations and regression plan. Do not change data semantics, partitioning contracts, workers, SLA, or storage format without approval.
4. For authorized local experiments use `benchmark(action, warmups=1, runs=3)` with a materializing action, identical data, environment, cache and partition conditions. Compare durations and outputs; document variance and lack of production representativeness.
5. Run independent regression tests and reconcile data before/after. Record actual measured results only; if environment is blocked, report exact limitation. Seek human approval for architecture and sizing changes.

## Outputs
docs/project/performance/<pipeline>-optimization.md; optional local benchmark evidence and scoped code changes after approval.

## Validation and acceptance
Evidence-linked bottleneck, repeatable baseline and candidate comparisons, identical business output, no unmeasured speedup claim, approved architecture/worker changes.

## Error handling and restrictions
If required information, permission or runtime is unavailable, stop the affected action, report the exact blocker and record a gap or test status; do not fabricate results. Never overwrite unrelated files, self-approve, deploy to any cloud, run Terraform apply/destroy, expose secrets or push. Request a human decision on scope/design/approval changes. Return changed files, commands and evidence, risks and next step.

## Dependencies
data-profiling, validate-transformation, review-data-quality, architecture-review.

## Example invocation
Codex `$optimize-spark-job` / Claude Code `/optimize-spark-job`: Inspect the UC-001 window sort and Gold groupBy; benchmark only after Spark is available and report unmeasured findings otherwise.

## Definition of Done
Required artifacts exist, references resolve, applicable validation was actually run or limitations recorded, human review is requested, and no unrelated files or approvals changed.

Read [detailed guidance](references/practice.md) before executing.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
