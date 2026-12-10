---
name: create-synapse-spark-job
description: Create a Synapse Spark application using the approved Azure Native (ADF + Synapse Spark) profile and engineering specifications.
---
# Create a Synapse Spark application

## Purpose and owner
Implement an approved Spark job definition and its Python package or notebook. Primary role: `data-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

## Inputs and preconditions
Read AGENTS.md, `config/project-profile.yaml`, `profiles/azure-native/README.md`, approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, data classification and allowed paths. Verify active profile is `azure-native` with `python -m scripts.profile validate --expect azure-native`. If inputs or design are missing, record a gap; do not invent values or fall back to another cloud.

## Procedure
1. Resolve exact scope, dependencies, approved resource ownership, security and environment constraints.
2. Use the approved Synapse runtime (Spark >=3.5 for the example). Use the existing SparkSession, approved linked service or managed identity; never put storage keys in code. Define job parameters, wheel dependencies, timeout, retries and log outputs. Use native Spark expressions and the shared business functions.
3. Reuse shared business functions, SQL, profiling and tests. Put provider runtime/I/O in profile-specific code; never duplicate rules in notebooks.
4. Produce/update `src/platform_runtime/synapse_job.py` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
5. Check job definition schema, attached runtime and library compatibility; test data, replay, permissions and reconciliation in authorized DEV.
6. Report files, commands, actual pass/fail/skip and unresolved dependencies. Do not mark planned or skipped results as passed.

## Acceptance and Definition of Done
Approved story and traceability references are preserved; provider-specific design/code reviewed; local checks and independent QA completed as applicable; cloud checks only after separate authorization. Draft plan does not imply deployability. Record gaps and stop for review. Never self-approve a gate, install unapproved external skills, push, create cloud resources, alter credentials, deploy or delete data.

## Invocation
Codex `$create-synapse-spark-job` or Claude Code `/create-synapse-spark-job`. Both read this canonical file. Example: implement only the approved US-ID; verify prerequisites and stop for human review.
