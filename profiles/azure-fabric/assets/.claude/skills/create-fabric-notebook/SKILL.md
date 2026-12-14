---
name: create-fabric-notebook
description: Create a Fabric Spark notebook using the approved Microsoft Fabric profile and engineering specifications.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create a Fabric Spark notebook

**Role / stage:** Integrate shared transformation logic into a Fabric notebook or Spark job. Primary role: `data-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

**Inputs:** Approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, classification and allowed paths. Validate selected profile before work.

## Execute
1. Select compatible Fabric runtime and approved Environment/library artifact. Bind the target lakehouse and approved ABFSS locations or managed table names; maintain transformations in Python source; generated standalone notebooks inline the reviewed sources. Parameterize inputs and outputs, log aggregate counts only. The three generated notebooks are portable Jupyter sources; the release renderer binds IDs and prepares Fabric ipynb create definitions.
2. Produce/update the Python source and regenerate `notebooks/platform/fabric_{bronze,silver,gold}.ipynb`, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
3. Execute with synthetic data in DEV, verify package import, Delta semantics, workspace access, replay, table registration if required, and capture actual evidence.

**Outputs / checks:** Approved design/code, tests and actual evidence; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).


## Fabric v0.8 reference
Use the selected project’s `docs/agentic/fabric-reference-guide.md`, `scripts.fabric_release` and physical Delta acceptance contract. Render offline only; never submit requests or execute cloud jobs as the agent. Review actual workspace and item IDs, schema mode, capacity, role assignments and DEV/UAT approval. Do not edit generated notebook artifacts directly.
