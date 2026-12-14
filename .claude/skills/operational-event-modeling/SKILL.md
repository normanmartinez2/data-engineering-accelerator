---
name: operational-event-modeling
description: Define a project operational event contract, IDs, taxonomy and correlation; map native events without recording secrets.
---

**Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.

# Operational Event Modeling

**Owner role:** `observability-engineer` (read-only specialist); parent coordinates permitted implementers. **Stage:** Inception / G2.

Read [full procedure](references/full-procedure.md) and the project-specific approved scope. Read the common JSON Schema and example in docs/agentic/observability. Map pipeline/job/attempt/native IDs and UTC times; event_id stays stable for transport retries; new attempt has own identity. Distinguish event time and ingestion time, status, metrics and error codes; omit unavailable values. Define versioning, bounded fields, extensions and redaction. Avoid payloads, PII, tokens or secrets; audit events come from authoritative systems.

**Outputs:** Return contract mapping, example sanitized events, query/reconciliation design and schema tests. Customer extensions need review; common baseline not a universal SDK.

Follow CLAUDE.md, context plan, selected profile and human approval policy. Use only actual evidence; no invented capabilities, dependencies or test results.
