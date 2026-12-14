---
name: monitoring-and-alerting
description: Design and prepare operational metrics, dashboards, freshness and alerting with named owners.
---

**Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.

# Monitoring And Alerting

**Owner role:** `observability-engineer` (read-only specialist); parent coordinates permitted implementers. **Stage:** G2–G3 design / G4 ready story.

Read [full procedure](references/full-procedure.md) and the project-specific approved scope. Define observable signals, window, thresholds, missing-data behavior, escalation owner, suppression/dedup, dashboard queries and retention. Use approved native monitoring if appropriate. Distinguish business SLA from telemetry health. At G4 implement only approved local artifacts; test synthetic events and rule behavior; no live configuration or delivery.

**Outputs:** Return metric definitions, draft queries/alert configs, runbook, tests and operator prerequisites. No assumption of available service/connector.

Follow CLAUDE.md, context plan, selected profile and human approval policy. Use only actual evidence; no invented capabilities, dependencies or test results.
