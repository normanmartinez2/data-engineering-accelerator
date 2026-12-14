---
name: configure-unity-catalog
description: Design Unity Catalog governance using the approved Azure Databricks profile and engineering specifications.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Design Unity Catalog governance

**Role / stage:** Define catalog/schema, storage credentials/external locations and grants for the approved design. Primary role: `cloud-infrastructure`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

**Inputs:** Approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, classification and allowed paths. Validate selected profile before work.

## Execute
1. Identify metastore assignment, access connector/managed identity, storage ACL/RBAC, external versus managed tables, grants, audit, lineage and environment boundaries. Use approved databricks-unity-catalog skill if installed. Do not use legacy DBFS mounts or assign broad admin by default.
2. Use the two Terraform roots `infrastructure/azure/` and `infrastructure/unity-catalog/`, approve prerequisites and produce/update the reviewed resource definitions and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
3. Validate least privilege, table ownership, authorized access tests, recovery and data isolation. Never create credentials or grants without explicit permission.

**Outputs / checks:** Approved design/code, tests and actual evidence; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

Use the selected profile README, the local Delta lab and independent QA as applicable. Never claim runtime certification from structural checks. Vendor skills must be hash-verified and human-reviewed.
