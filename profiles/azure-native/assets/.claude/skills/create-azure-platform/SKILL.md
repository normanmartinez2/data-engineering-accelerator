---
name: create-azure-platform
description: Design Azure native infrastructure using the approved Azure Native (ADF + Synapse Spark) profile and engineering specifications.
---
# Design Azure native infrastructure

**Role / stage:** Implement reviewed AzureRM modules only for the approved landing zone. Primary role: `cloud-infrastructure`. Data Architect and QA/Security review as appropriate. Stage G4, after G0–G3 and scoped human authorization; G2 may produce a design proposal only.

**Inputs:** Approved UC/FR/BR/DS/MAP/PL/US/TC, ADR, target contract, classification and allowed paths. Validate selected profile before work.

## v0.9 reference workflow
Review infrastructure/azure Terraform, actual environment naming, remote state, operator subnet/DNS, endpoints, managed identities and scoped storage RBAC. Check separate Synapse RBAC for ADF; do not auto-approve endpoints or apply. Read `docs/agentic/azure-native-reference-guide.md`. Cloud runtime remains uncertified.

## Execute
1. Review tenant/subscription/region, existing resource groups, network/DNS, storage HNS, encryption, RBAC/ACLs, managed identity, Key Vault and approved state. Assign ownership between Terraform and ADF/Synapse. Use Azure Monitor per requirements; no default public endpoints or account-wide privileges.
2. Produce/update `infrastructure/README.md` and any additional approved artifacts, plus tests, manifest/contract links and workpack evidence. Do not modify unassigned paths.
3. Validate provider/schema, state isolation, plan and security controls. Do not plan against live cloud or apply without separate authorization.

**Outputs / checks:** Approved design/code, tests and actual evidence; no deployment.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
