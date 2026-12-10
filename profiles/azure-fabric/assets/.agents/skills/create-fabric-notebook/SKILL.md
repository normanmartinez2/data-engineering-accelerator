---
name: create-fabric-notebook
description: Create a Fabric Spark notebook using the approved Microsoft Fabric profile and engineering specifications.
---
# Create a Fabric Spark notebook

## Purpose and owner
Integrate shared transformation logic into a Fabric notebook or Spark job. Primary role: `data-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

## Inputs and preconditions
Read AGENTS.md, `config/project-profile.yaml`, `profiles/azure-fabric/README.md`, approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, data classification and allowed paths. Verify active profile is `azure-fabric` with `python -m scripts.profile validate --expect azure-fabric`. If inputs or design are missing, record a gap; do not invent values or fall back to another cloud.

## Procedure
1. Resolve exact scope, dependencies, approved resource ownership, security and environment constraints.
2. Select compatible Fabric runtime and approved Environment/library artifact. Bind the target lakehouse and approved ABFSS locations or managed table names; keep transformations in the package, not duplicated in cells. Parameterize inputs and outputs, log aggregate counts only. The supplied notebook is portable Jupyter source, not a Fabric Git item export.
3. Reuse shared business functions, SQL, profiling and tests. Put provider runtime/I/O in profile-specific code; never duplicate rules in notebooks.
4. Produce/update `notebooks/platform/fabric_customers.ipynb` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
5. Execute with synthetic data in DEV, verify package import, Delta semantics, workspace access, replay, table registration if required, and capture actual evidence.
6. Report files, commands, actual pass/fail/skip and unresolved dependencies. Do not mark planned or skipped results as passed.

## Acceptance and Definition of Done
Approved story and traceability references are preserved; provider-specific design/code reviewed; local checks and independent QA completed as applicable; cloud checks only after separate authorization. Draft plan does not imply deployability. Record gaps and stop for review. Never self-approve a gate, install unapproved external skills, push, create cloud resources, alter credentials, deploy or delete data.

## Invocation
Codex `$create-fabric-notebook` or Claude Code `/create-fabric-notebook`. Both read this canonical file. Example: implement only the approved US-ID; verify prerequisites and stop for human review.
