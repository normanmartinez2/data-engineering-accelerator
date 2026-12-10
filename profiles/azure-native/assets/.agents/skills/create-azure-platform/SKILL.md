---
name: create-azure-platform
description: Design Azure native infrastructure using the approved Azure Native (ADF + Synapse Spark) profile and engineering specifications.
---
# Design Azure native infrastructure

## Purpose and owner
Implement reviewed AzureRM modules only for the approved landing zone. Primary role: `cloud-infrastructure`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

## Inputs and preconditions
Read AGENTS.md, `config/project-profile.yaml`, `profiles/azure-native/README.md`, approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, data classification and allowed paths. Verify active profile is `azure-native` with `python -m scripts.profile validate --expect azure-native`. If inputs or design are missing, record a gap; do not invent values or fall back to another cloud.

## Procedure
1. Resolve exact scope, dependencies, approved resource ownership, security and environment constraints.
2. Review tenant/subscription/region, existing resource groups, network/DNS, storage HNS, encryption, RBAC/ACLs, managed identity, Key Vault and approved state. Assign ownership between Terraform and ADF/Synapse. Use Azure Monitor per requirements; no default public endpoints or account-wide privileges.
3. Reuse shared business functions, SQL, profiling and tests. Put provider runtime/I/O in profile-specific code; never duplicate rules in notebooks.
4. Produce/update `infrastructure/README.md` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
5. Validate provider/schema, state isolation, plan and security controls. Do not plan against live cloud or apply without separate authorization.
6. Report files, commands, actual pass/fail/skip and unresolved dependencies. Do not mark planned or skipped results as passed.

## Acceptance and Definition of Done
Approved story and traceability references are preserved; provider-specific design/code reviewed; local checks and independent QA completed as applicable; cloud checks only after separate authorization. Draft plan does not imply deployability. Record gaps and stop for review. Never self-approve a gate, install unapproved external skills, push, create cloud resources, alter credentials, deploy or delete data.

## Invocation
Codex `$create-azure-platform` or Claude Code `/create-azure-platform`. Both read this canonical file. Example: implement only the approved US-ID; verify prerequisites and stop for human review.
