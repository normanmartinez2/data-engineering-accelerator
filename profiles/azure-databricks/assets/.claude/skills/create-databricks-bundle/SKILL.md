---
name: create-databricks-bundle
description: Design Databricks Declarative Automation Bundle using the approved Azure Databricks profile and engineering specifications.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Design Databricks Declarative Automation Bundle

**Role / stage:** Build reviewed job/pipeline bundle definitions and environment targets. Primary role: `devops-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

**Inputs:** Approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, classification and allowed paths. Validate selected profile before work.

## Execute
1. Confirm Terraform versus bundle resource ownership (never two owners). Define artifact wheel, explicit dev/uat target workspace (PROD outside reference) and run-as identities, existing compute or policy constraints, task resources and variables. Use the v0.6 `databricks.yml` and `resources/customer_order.job.yml` reference only after design approval; validate with pinned CLI and authorized identity. Consult approved databricks-dabs when available.
2. Produce/update `databricks.yml`, `resources/customer_order.job.yml` and wheel packaging and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
3. Validate bundle schema and target bindings, artifact hashes, environment separation and reviewed plan; deploy only with separate authorization. No default deployable bundle with unknown IDs.

**Outputs / checks:** Approved design/code, tests and actual evidence; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

Use the selected profile README, the local Delta lab and independent QA as applicable. Never claim runtime certification from structural checks. Vendor skills must be hash-verified and human-reviewed.
