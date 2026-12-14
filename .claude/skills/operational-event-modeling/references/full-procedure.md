# operational-event-modeling — procedure

Stage: Inception / G2. **Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.


1. Resolve actual project phase, authorized scope and bounded confirmed facts; identify conflicts/gaps and ask the parent for missing evidence.
2. Read the common JSON Schema and example in docs/agentic/observability. Map pipeline/job/attempt/native IDs and UTC times; event_id stays stable for transport retries; new attempt has own identity. Distinguish event time and ingestion time, status, metrics and error codes; omit unavailable values. Define versioning, bounded fields, extensions and redaction. Avoid payloads, PII, tokens or secrets; audit events come from authoritative systems.
3. Return contract mapping, example sanitized events, query/reconciliation design and schema tests. Customer extensions need review; common baseline not a universal SDK.
4. Review the minimum event contract and acceptance checklist where applicable; see `docs/agentic/observability-guide.md`, `docs/agentic/observability/architecture-patterns.md`, `docs/agentic/observability/acceptance-checklist.md`. Technical patterns are alternatives, not deployed integrations. Do not claim tests were run without actual results.
5. Stop at required human approval or operator boundary; parent reports decisions, actual results and blockers.
