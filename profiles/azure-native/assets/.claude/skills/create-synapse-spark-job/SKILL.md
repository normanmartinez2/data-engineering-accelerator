---
name: create-synapse-spark-job
description: Create a Synapse Spark application using the approved Azure Native (ADF + Synapse Spark) profile and engineering specifications.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create a Synapse Spark application

**Role / stage:** Implement an approved Spark job definition and its Python package or notebook. Primary role: `data-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

**Inputs:** Approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, classification and allowed paths. Validate selected profile before work.

## v0.9 reference workflow
Implement pure Spark code in src/platform_runtime; generate Synapse notebooks from source and bind the actual approved ADLS and pool. Use run_synapse_local with REQUIRE_DELTA=1 and independent validator. No writes to arbitrary paths. Read `docs/agentic/azure-native-reference-guide.md`. Cloud runtime remains uncertified.

## Execute
1. Use the approved Synapse runtime (Spark >=3.5 for the example). Use the existing SparkSession, approved linked service or managed identity; never put storage keys in code. Define job parameters, wheel dependencies, timeout, retries and log outputs. Use native Spark expressions and the shared business functions.
2. Produce/update `src/platform_runtime/synapse_job.py` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
3. Check job definition schema, attached runtime and library compatibility; test data, replay, permissions and reconciliation in authorized DEV.

**Outputs / checks:** Approved design/code, tests and actual evidence; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
