---
name: pipeline-instrumentation
description: Integrate the approved observability design into pipelines, jobs, notebooks or services with local tests.
---

**Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.

# Pipeline Instrumentation

**Owner role:** `observability-engineer` (read-only specialist); parent coordinates permitted implementers. **Stage:** G2 design / G4 ready story only.

Read [full procedure](references/full-procedure.md) and the project-specific approved scope. G2 produces design only. At G4 verify G0–G3 and actual ready story, approved logging design and owned paths. Reuse existing project logging before creating new services. Coordinate data-engineer and cloud-infrastructure; implement only selected transport/store, native diagnostics config and instrumentation as required. Propagate correlation and native IDs, preserve original exceptions and job status; record actual metrics with defined units; never log row payloads. Validate failure, retries and cancellation reconciliation. No cloud calls, secrets, permissions changes or deployment.

**Outputs:** Return file diffs, sanitized test results and limitations. Missing runtime/approval or unsupported operation becomes blocker; separate operator performs approved physical checks.

Follow CLAUDE.md, context plan, selected profile and human approval policy. Use only actual evidence; no invented capabilities, dependencies or test results.
