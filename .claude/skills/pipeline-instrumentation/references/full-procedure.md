# pipeline-instrumentation — procedure

Stage: G2 design / G4 ready story only. **Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.


1. Resolve actual project phase, authorized scope and bounded confirmed facts; identify conflicts/gaps and ask the parent for missing evidence.
2. G2 produces design only. At G4 verify G0–G3 and actual ready story, approved logging design and owned paths. Reuse existing project logging before creating new services. Coordinate data-engineer and cloud-infrastructure; implement only selected transport/store, native diagnostics config and instrumentation as required. Propagate correlation and native IDs, preserve original exceptions and job status; record actual metrics with defined units; never log row payloads. Validate failure, retries and cancellation reconciliation. No cloud calls, secrets, permissions changes or deployment.
3. Return file diffs, sanitized test results and limitations. Missing runtime/approval or unsupported operation becomes blocker; separate operator performs approved physical checks.
4. Review the minimum event contract and acceptance checklist where applicable; see `docs/agentic/observability-guide.md`, `docs/agentic/observability/architecture-patterns.md`, `docs/agentic/observability/acceptance-checklist.md`. Technical patterns are alternatives, not deployed integrations. Do not claim tests were run without actual results.
5. Stop at required human approval or operator boundary; parent reports decisions, actual results and blockers.
