# monitoring-and-alerting — procedure

Stage: G2–G3 design / G4 ready story. **Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.


1. Resolve actual project phase, authorized scope and bounded confirmed facts; identify conflicts/gaps and ask the parent for missing evidence.
2. Define observable signals, window, thresholds, missing-data behavior, escalation owner, suppression/dedup, dashboard queries and retention. Use approved native monitoring if appropriate. Distinguish business SLA from telemetry health. At G4 implement only approved local artifacts; test synthetic events and rule behavior; no live configuration or delivery.
3. Return metric definitions, draft queries/alert configs, runbook, tests and operator prerequisites. No assumption of available service/connector.
4. Review the minimum event contract and acceptance checklist where applicable; see `docs/agentic/observability-guide.md`, `docs/agentic/observability/architecture-patterns.md`, `docs/agentic/observability/acceptance-checklist.md`. Technical patterns are alternatives, not deployed integrations. Do not claim tests were run without actual results.
5. Stop at required human approval or operator boundary; parent reports decisions, actual results and blockers.
