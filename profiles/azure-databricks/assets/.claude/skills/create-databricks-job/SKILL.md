---
name: create-databricks-job
description: Create a Databricks Lakeflow Job using the approved Azure Databricks profile and engineering specifications.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create a Databricks Lakeflow Job

**Role / stage:** Create the approved job task integration using shared Spark functions. Primary role: `data-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

**Inputs:** Approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, classification and allowed paths. Validate selected profile before work.

## Execute
1. Use approved Databricks Runtime/compute policy, identity, workspace and Unity Catalog external or managed data layout. Define task graph, parameters, job concurrency, wheel libraries, retries and output contract. Consult the approved databricks-jobs skill if installed; otherwise official docs.
2. Use or extend `src/platform_runtime/databricks_job.py`, `order_transformations.py` and `resources/customer_order.job.yml` (v0.6 batch reference). Produce/update the approved implementation and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
3. Validate runtime version, task definition, identity, Delta output, replay and reconciliations. No workspace calls or compute creation without separate approval.

**Outputs / checks:** Approved design/code, tests and actual evidence; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

Use the selected profile README, the local Delta lab and independent QA as applicable. Never claim runtime certification from structural checks. Vendor skills must be hash-verified and human-reviewed.
