# observability-testing — procedure

Stage: G2/G3 test design / G4–G6 review. **Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.


1. Resolve actual project phase, authorized scope and bounded confirmed facts; identify conflicts/gaps and ask the parent for missing evidence.
2. Create positive and negative cases: start/success/failure, metrics unknown vs zero, original exception preserved, stable ID on retries, duplicates/out-of-order, cancellation/reconciliation, outage/fail-open or fail-closed approved behavior, retention/redaction/authorization, alerts. Use synthetic data and permitted local checks. Require independent QA and operator evidence for deployed behavior; mocks are not cloud certification.
3. Return pass/fail/skip with test IDs, observed artifacts and gaps; recommend hold on missing required evidence. Never write protected evidence/approval records.
4. Review the minimum event contract and acceptance checklist where applicable; see `docs/agentic/observability-guide.md`, `docs/agentic/observability/architecture-patterns.md`, `docs/agentic/observability/acceptance-checklist.md`. Technical patterns are alternatives, not deployed integrations. Do not claim tests were run without actual results.
5. Stop at required human approval or operator boundary; parent reports decisions, actual results and blockers.
