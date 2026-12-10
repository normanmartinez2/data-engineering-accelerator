---
name: create-databricks-job
description: Create a Databricks Lakeflow Job using the approved Azure Databricks profile and engineering specifications.
---
# Create a Databricks Lakeflow Job

## Purpose and owner
Create the approved job task integration using shared Spark functions. Primary role: `data-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

## Inputs and preconditions
Read AGENTS.md, `config/project-profile.yaml`, `profiles/azure-databricks/README.md`, approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, data classification and allowed paths. Verify active profile is `azure-databricks` with `python -m scripts.profile validate --expect azure-databricks`. If inputs or design are missing, record a gap; do not invent values or fall back to another cloud.

## Procedure
1. Resolve exact scope, dependencies, approved resource ownership, security and environment constraints.
2. Use approved Databricks Runtime/compute policy, identity, workspace and Unity Catalog external or managed data layout. Define task graph, parameters, job concurrency, wheel libraries, retries and output contract. Consult the approved databricks-jobs skill if installed; otherwise official docs.
3. Reuse shared business functions, SQL, profiling and tests. Put provider runtime/I/O in profile-specific code; never duplicate rules in notebooks.
4. Produce/update `src/platform_runtime/databricks_job.py` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
5. Validate runtime version, task definition, identity, Delta output, replay and reconciliations. No workspace calls or compute creation without separate approval.
6. Report files, commands, actual pass/fail/skip and unresolved dependencies. Do not mark planned or skipped results as passed.

## Acceptance and Definition of Done
Approved story and traceability references are preserved; provider-specific design/code reviewed; local checks and independent QA completed as applicable; cloud checks only after separate authorization. Draft plan does not imply deployability. Record gaps and stop for review. Never self-approve a gate, install unapproved external skills, push, create cloud resources, alter credentials, deploy or delete data.

## Invocation
Codex `$create-databricks-job` or Claude Code `/create-databricks-job`. Both read this canonical file. Example: implement only the approved US-ID; verify prerequisites and stop for human review.
