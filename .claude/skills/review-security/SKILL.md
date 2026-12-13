---
name: review-security
description: Review security without editing. Use for matching repository tasks.
---
# Review security without editing

**Role / stage:** security-reviewer · G5

**Inputs:** Approved architecture, classification, permissions, source and deployment changes.

## Execute
1. Review trust boundaries, identity/RBAC/IAM, encryption, key/secret references, network exposure, logs and state. Check both provider and application ownership and supply chain.
2. Verify least privilege, approved access, non-production identities and absence of secrets; classify findings with evidence and owners.

**Outputs / checks:** Security review and unresolved risks; no credential reads, writes or self-approval.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

For SharePoint/document search, load the knowledge foundation reference under create-data-pipeline. Verify user/group authorization, ACL revocation and deletion, not merely document ingestion success.
