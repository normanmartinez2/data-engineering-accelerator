---
name: create-sql-transformation
description: Create reviewed Spark SQL transformations and package them for the selected runtime and notebooks.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# create-sql-transformation

**Role / stage:**
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer, devops-engineer.
- Stage: G4.

**Inputs:** Approved UC/FR/BR, target grain, source/target contracts, mappings, joins/aggregation definitions, story and tests.

G0–G3 approval and authorized story; expected null and unmatched behavior, measure and cardinality agreed.

## Execute
1. Review desired output grain, source columns and business rules. Propose deterministic static Spark SQL with explicit projections and safe joins. Record UC/BR IDs in comments.
2. Place query in src/sql/<layer>/<name>.sql. Use static named temporary views; no dynamic external SQL, string-interpolated values or DDL/DML. SQL asset is trusted reviewed code, not a sandbox.
3. Regenerate `python -m scripts.build_sql_bundle` and use `datalake.sql_executor.execute_sql(spark, asset, inputs)` in a fresh Spark session or with unique view names. Inputs must belong to the same Spark session.
4. Test expected schema, nulls, joins and aggregation reconciliation. Compare independently calculated expected results. Include a negative test for invalid asset or name.
5. Run the active-profile packaging check. For aws-glue only, run `python -m scripts.profile run build`, verify the SQL bundle and executor inside datalake.zip and check --check in CI. Integrate runtime I/O only under the authorized story; review packaging and deployment manifest.

**Outputs / checks:** src/sql/<layer>/*.sql, regenerated src/datalake/sql_bundle.py, tests, relevant profile integration and packaging evidence.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Practical reference](references/practice.md). [Technical patterns](references/technical-patterns.md).
