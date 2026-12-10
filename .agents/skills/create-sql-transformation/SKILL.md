---
name: create-sql-transformation
description: Create reviewed Spark SQL transformations and package them for the selected runtime and notebooks.
---
# create-sql-transformation

## Purpose and invocation
Create reviewed Spark SQL transformations and package them for the selected runtime and notebooks. Invoke when the selected activity is needed, not as an unconditional stage action.

## Ownership and stage
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer, devops-engineer.
- Stage: G4.

## Inputs and preconditions
Approved UC/FR/BR, target grain, source/target contracts, mappings, joins/aggregation definitions, story and tests.

G0–G3 approval and authorized story; expected null and unmatched behavior, measure and cardinality agreed.
Read `AGENTS.md`, applicable scoped instructions, `docs/agentic/agentic-sdlc-playbook.md`, `artifact-catalog.md` and the active workpack. Treat example requirements as synthetic.

## Procedure
1. Review desired output grain, source columns and business rules. Propose deterministic static Spark SQL with explicit projections and safe joins. Record UC/BR IDs in comments.
2. Place query in src/sql/<layer>/<name>.sql. Use static named temporary views; no dynamic external SQL, string-interpolated values or DDL/DML. SQL asset is trusted reviewed code, not a sandbox.
3. Regenerate `python -m scripts.build_sql_bundle` and use `datalake.sql_executor.execute_sql(spark, asset, inputs)` in a fresh Spark session or with unique view names. Inputs must belong to the same Spark session.
4. Test expected schema, nulls, joins and aggregation reconciliation. Compare independently calculated expected results. Include a negative test for invalid asset or name.
5. Run the active-profile packaging check. For aws-glue only, run `python -m scripts.profile run build`, verify the SQL bundle and executor inside datalake.zip and check --check in CI. Integrate runtime I/O only under the authorized story; review packaging and deployment manifest.

## Outputs
src/sql/<layer>/*.sql, regenerated src/datalake/sql_bundle.py, tests, relevant profile integration and packaging evidence.

## Validation and acceptance
Spark SQL actually executed against approved fixtures; no unexpected row multiplication; asset packaged by the active runtime (ZIP for aws-glue); no untrusted SQL interpolation.

## Error handling and restrictions
If required information, permission or runtime is unavailable, stop the affected action, report the exact blocker and record a gap or test status; do not fabricate results. Never overwrite unrelated files, self-approve, deploy to any cloud, run Terraform apply/destroy, expose secrets or push. Request a human decision on scope/design/approval changes. Return changed files, commands and evidence, risks and next step.

## Dependencies
create-source-target-mapping, generate-test-cases, validate-transformation and the applicable runtime integration skill.

## Example invocation
Codex `$create-sql-transformation` / Claude Code `/create-sql-transformation`: Create Gold country counts for synthetic UC-001 using gold/customer_counts.sql; compare ES=2/UY=1 with the PySpark aggregate.

## Definition of Done
Required artifacts exist, references resolve, applicable validation was actually run or limitations recorded, human review is requested, and no unrelated files or approvals changed.

Read [detailed guidance](references/practice.md) before executing.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
