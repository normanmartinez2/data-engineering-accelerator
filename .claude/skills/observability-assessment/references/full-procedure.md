# observability-assessment — procedure

Stage: Global Discovery / G0–G1. **Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.


1. Resolve actual project phase, authorized scope and bounded confirmed facts; identify conflicts/gaps and ask the parent for missing evidence.
2. Use bounded confirmed KB records via parent; gather business criticality, run frequency/volume, expected event rate, retention, privacy, RPO/RTO, SLA, existing monitoring and network/identity constraints. Separate source-backed facts from candidate assumptions. Ask only unresolved material questions; no provider selection or code.
3. Return evidence-linked requirements, gaps with owner and impact, proposed minimum coverage and questions. Parent updates editable foundation or workpack drafts; no approval.
4. Review the minimum event contract and acceptance checklist where applicable; see `docs/agentic/observability-guide.md`, `docs/agentic/observability/architecture-patterns.md`, `docs/agentic/observability/acceptance-checklist.md`. Technical patterns are alternatives, not deployed integrations. Do not claim tests were run without actual results.
5. Stop at required human approval or operator boundary; parent reports decisions, actual results and blockers.
