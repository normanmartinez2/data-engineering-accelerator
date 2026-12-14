---
name: observability-design
description: Design client-specific logging, monitoring and audit architecture, including persistence and ingestion trade-offs.
---

**Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.

# Observability Design

**Owner role:** `observability-engineer` (read-only specialist); parent coordinates permitted implementers. **Stage:** Global Inception / G2.

Read [full procedure](references/full-procedure.md) and the project-specific approved scope. Review assessment, selected or candidate profile, existing approved services and access constraints. Compare reuse/native diagnostics, direct publish, HTTP ingestion, durable queue and storage; prefer simplest viable design. Evaluate throughput, retention, cost drivers, query patterns, outage independence, auth, network, DLQ, replay, dedup and monitoring failure policy. Verify platform availability from authorized evidence; unknowns remain gaps.

**Outputs:** Return proposed architecture, options/tradeoffs, ADR, event flow, security, cost assumptions and acceptance criteria. No provisioning or automatic technology selection.

Follow CLAUDE.md, context plan, selected profile and human approval policy. Use only actual evidence; no invented capabilities, dependencies or test results.
