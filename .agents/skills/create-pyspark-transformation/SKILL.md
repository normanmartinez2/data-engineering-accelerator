---
name: create-pyspark-transformation
description: Implement pure reusable PySpark transformations from approved contracts, mappings and business rules.
---
# create-pyspark-transformation

## Purpose and invocation
Implement pure reusable PySpark transformations from approved contracts, mappings and business rules. Invoke when the selected activity is needed, not as an unconditional stage action.

## Ownership and stage
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer.
- Stage: G4 only for production code.

## Inputs and preconditions
Approved UC, FR/NFR, BR, source/target DS, MAP, quality rules, US and planned TC IDs.

G0–G3 approved for increment; story ready and explicitly authorized; inputs/outputs and null/dedup/join semantics defined.
Read `AGENTS.md`, applicable scoped instructions, `docs/agentic/agentic-sdlc-playbook.md`, `artifact-catalog.md` and the active workpack. Treat example requirements as synthetic.

## Procedure
1. Read approved contracts, mapping and tests. Identify grain, keys, join cardinality, error and quarantine policy; stop on ambiguous mapping or missing precedence.
2. Reuse existing modules before creating new code. Implement small typed DataFrame-to-DataFrame functions in src/datalake; separate platform read/write and runtime arguments. Implement exact mapping, explicit conversions, null/invalid behavior, UTC and deterministic tie-breaks.
3. Use native Spark operations and named columns, avoid collect/toPandas for raw datasets and unnecessary UDFs/shuffles. For joins verify row multiplication and unmatched handling. For aggregations confirm measure and grain. Incremental/watermark logic only if approved.
4. Create tests independently from BR/TC and target contract. Include positive/negative, boundaries, replay, dedup tie, schema, quarantine and reconciliation. Record IDs in code/docstrings and test evidence.
5. Call validate-transformation; then select the active-profile runtime integration skill. Do not deploy or change architecture without approval.

## Outputs
src/datalake/ existing package or transformations module, tests/unit and integration specs, mapping/TC trace and actual evidence; no cloud write.

## Validation and acceptance
Local PySpark tests execute; untested is not pass; schema and expected outputs agree; no hardcoded cloud storage paths, credentials or new business semantics.

## Error handling and restrictions
If required information, permission or runtime is unavailable, stop the affected action, report the exact blocker and record a gap or test status; do not fabricate results. Never overwrite unrelated files, self-approve, deploy to any cloud, run Terraform apply/destroy, expose secrets or push. Request a human decision on scope/design/approval changes. Return changed files, commands and evidence, risks and next step.

## Dependencies
create-data-contract, create-source-target-mapping, generate-test-cases; next validate-transformation and the active-profile runtime integration skill.

## Example invocation
Codex `$create-pyspark-transformation` / Claude Code `/create-pyspark-transformation`: Implement authorized US for normalization and dedup using MAP-001 and BR IDs; reuse customer_analytics.transform_customers for the synthetic demo only.

## Definition of Done
Required artifacts exist, references resolve, applicable validation was actually run or limitations recorded, human review is requested, and no unrelated files or approvals changed.

Read [detailed guidance](references/practice.md) before executing.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
