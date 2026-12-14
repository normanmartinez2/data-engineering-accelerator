---
name: incident-analysis
description: Analyze authorized operational evidence and correlate incidents without accessing live cloud or changing production.
---

**Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.

# Incident Analysis

**Owner role:** `observability-engineer` (read-only specialist); parent coordinates permitted implementers. **Stage:** G4–G6 / operations consultation.

Read [full procedure](references/full-procedure.md) and the project-specific approved scope. Use only authorized sanitized log exports or approved project evidence; ask for scope/time window and access authorization, not credentials. Correlate IDs, timestamps, attempts and source authority; distinguish symptoms, hypotheses and verified causes; report missing events. Do not query cloud directly, remediate or replay.

**Outputs:** Return timeline, impact, confidence, hypotheses, proposed investigation and remediation plan for human approval. No operational access provided by this skill.

Follow CLAUDE.md, context plan, selected profile and human approval policy. Use only actual evidence; no invented capabilities, dependencies or test results.
