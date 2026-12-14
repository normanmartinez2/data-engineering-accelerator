---
name: create-adf-pipeline
description: Create an Azure Data Factory pipeline using the approved Azure Native (ADF + Synapse Spark) profile and engineering specifications.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create an Azure Data Factory pipeline

**Role / stage:** Translate the approved pipeline DAG to ADF orchestration. Primary role: `data-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

**Inputs:** Approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, classification and allowed paths. Validate selected profile before work.

## v0.9 reference workflow
Use scripts.azure_native_release to render MSI AzureSynapseArtifacts and SynapseNotebook DAG; validate success dependencies, concurrency=1, no triggers, exact workspace/pool/target. PUT can overwrite; inspect existing items and require human release. Read `docs/agentic/azure-native-reference-guide.md`. Cloud runtime remains uncertified.

## Execute
1. Resolve linked service and integration runtime references, parameters and dataset contracts; choose Copy and Synapse Spark job/notebook activities according to scope. Wire dependencies on success, explicit error branches, bounded retries and run IDs. Do not copy real data or publish ADF resources.
2. Produce/update `platform/adf-pipeline-plan.yaml` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
3. Validate activity dependencies, error branch, parameter binding, identity and DEV run evidence; internal plan is not ADF deployable JSON; review the renderer output.

**Outputs / checks:** Approved design/code, tests and actual evidence; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
