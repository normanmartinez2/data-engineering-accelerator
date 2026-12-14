# observability-design — procedure

Stage: Global Inception / G2. **Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.


1. Resolve actual project phase, authorized scope and bounded confirmed facts; identify conflicts/gaps and ask the parent for missing evidence.
2. Review assessment, selected or candidate profile, existing approved services and access constraints. Compare reuse/native diagnostics, direct publish, HTTP ingestion, durable queue and storage; prefer simplest viable design. Evaluate throughput, retention, cost drivers, query patterns, outage independence, auth, network, DLQ, replay, dedup and monitoring failure policy. Verify platform availability from authorized evidence; unknowns remain gaps.
3. Return proposed architecture, options/tradeoffs, ADR, event flow, security, cost assumptions and acceptance criteria. No provisioning or automatic technology selection.
4. Review the minimum event contract and acceptance checklist where applicable; see `docs/agentic/observability-guide.md`, `docs/agentic/observability/architecture-patterns.md`, `docs/agentic/observability/acceptance-checklist.md`. Technical patterns are alternatives, not deployed integrations. Do not claim tests were run without actual results.
5. Stop at required human approval or operator boundary; parent reports decisions, actual results and blockers.
