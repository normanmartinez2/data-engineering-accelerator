---
name: create-databricks-bundle
description: Design Databricks Declarative Automation Bundle using the approved Azure Databricks profile and engineering specifications.
---
# Design Databricks Declarative Automation Bundle

## Purpose and owner
Build reviewed job/pipeline bundle definitions and environment targets. Primary role: `devops-engineer`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

## Inputs and preconditions
Read AGENTS.md, `config/project-profile.yaml`, `profiles/azure-databricks/README.md`, approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, data classification and allowed paths. Verify active profile is `azure-databricks` with `python -m scripts.profile validate --expect azure-databricks`. If inputs or design are missing, record a gap; do not invent values or fall back to another cloud.

## Procedure
1. Resolve exact scope, dependencies, approved resource ownership, security and environment constraints.
2. Confirm Terraform versus bundle resource ownership (never two owners). Define artifact wheel, dev/uat/prod target workspace and run-as identities, existing compute or policy constraints, task resources and variables. Convert the draft plan to real bundle configuration only after design approval; validate with pinned CLI and authorized identity. Consult approved databricks-dabs when available.
3. Reuse shared business functions, SQL, profiling and tests. Put provider runtime/I/O in profile-specific code; never duplicate rules in notebooks.
4. Produce/update `platform/bundle-plan.yaml` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
5. Validate bundle schema and target bindings, artifact hashes, environment separation and reviewed plan; deploy only with separate authorization. No default deployable bundle with unknown IDs.
6. Report files, commands, actual pass/fail/skip and unresolved dependencies. Do not mark planned or skipped results as passed.

## Acceptance and Definition of Done
Approved story and traceability references are preserved; provider-specific design/code reviewed; local checks and independent QA completed as applicable; cloud checks only after separate authorization. Draft plan does not imply deployability. Record gaps and stop for review. Never self-approve a gate, install unapproved external skills, push, create cloud resources, alter credentials, deploy or delete data.

## Invocation
Codex `$create-databricks-bundle` or Claude Code `/create-databricks-bundle`. Both read this canonical file. Example: implement only the approved US-ID; verify prerequisites and stop for human review.
