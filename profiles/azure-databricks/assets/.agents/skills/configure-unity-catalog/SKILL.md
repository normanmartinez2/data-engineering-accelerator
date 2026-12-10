---
name: configure-unity-catalog
description: Design Unity Catalog governance using the approved Azure Databricks profile and engineering specifications.
---
# Design Unity Catalog governance

## Purpose and owner
Define catalog/schema, storage credentials/external locations and grants for the approved design. Primary role: `cloud-infrastructure`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

## Inputs and preconditions
Read AGENTS.md, `config/project-profile.yaml`, `profiles/azure-databricks/README.md`, approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, data classification and allowed paths. Verify active profile is `azure-databricks` with `python -m scripts.profile validate --expect azure-databricks`. If inputs or design are missing, record a gap; do not invent values or fall back to another cloud.

## Procedure
1. Resolve exact scope, dependencies, approved resource ownership, security and environment constraints.
2. Identify metastore assignment, access connector/managed identity, storage ACL/RBAC, external versus managed tables, grants, audit, lineage and environment boundaries. Use approved databricks-unity-catalog skill if installed. Do not use legacy DBFS mounts or assign broad admin by default.
3. Reuse shared business functions, SQL, profiling and tests. Put provider runtime/I/O in profile-specific code; never duplicate rules in notebooks.
4. Produce/update `infrastructure/README.md` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
5. Validate least privilege, table ownership, authorized access tests, recovery and data isolation. Never create credentials or grants without explicit permission.
6. Report files, commands, actual pass/fail/skip and unresolved dependencies. Do not mark planned or skipped results as passed.

## Acceptance and Definition of Done
Approved story and traceability references are preserved; provider-specific design/code reviewed; local checks and independent QA completed as applicable; cloud checks only after separate authorization. Draft plan does not imply deployability. Record gaps and stop for review. Never self-approve a gate, install unapproved external skills, push, create cloud resources, alter credentials, deploy or delete data.

## Invocation
Codex `$configure-unity-catalog` or Claude Code `/configure-unity-catalog`. Both read this canonical file. Example: implement only the approved US-ID; verify prerequisites and stop for human review.
