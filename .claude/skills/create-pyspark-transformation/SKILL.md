---
name: create-pyspark-transformation
description: Implement pure reusable PySpark transformations from approved contracts, mappings and business rules.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# create-pyspark-transformation

**Role / stage:**
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer.
- Stage: G4 only for production code.

**Inputs:** Approved UC, FR/NFR, BR, source/target DS, MAP, quality rules, US and planned TC IDs.

G0–G3 approved for increment; story ready and explicitly authorized; inputs/outputs and null/dedup/join semantics defined.

## Execute
1. Read approved contracts, mapping and tests. Identify grain, keys, join cardinality, error and quarantine policy; stop on ambiguous mapping or missing precedence.
2. Reuse existing modules before creating new code. Implement small typed DataFrame-to-DataFrame functions in src/datalake; separate platform read/write and runtime arguments. Implement exact mapping, explicit conversions, null/invalid behavior, UTC and deterministic tie-breaks.
3. Use native Spark operations and named columns, avoid collect/toPandas for raw datasets and unnecessary UDFs/shuffles. For joins verify row multiplication and unmatched handling. For aggregations confirm measure and grain. Incremental/watermark logic only if approved.
4. Create tests independently from BR/TC and target contract. Include positive/negative, boundaries, replay, dedup tie, schema, quarantine and reconciliation. Record IDs in code/docstrings and test evidence.
5. Call validate-transformation; then select the active-profile runtime integration skill. Do not deploy or change architecture without approval.

**Outputs / checks:** src/datalake/ existing package or transformations module, tests/unit and integration specs, mapping/TC trace and actual evidence; no cloud write.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Practical reference](references/practice.md). [Technical patterns](references/implementation-patterns.md).

For SCD1/SCD2 use the bounded incremental reference to verify event ordering, key uniqueness and half-open intervals. Use approved Spark/Delta adapters; never treat SQLite as a distributed runtime.
