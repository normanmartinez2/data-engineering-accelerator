---
name: observability-testing
description: Review observability evidence, schema, correlation, reliability, redaction and failure semantics.
---

**Instance scope:** use the project_path resolved by the parent from the instance briefing. Read authorized project files with explicit child paths; common technical guidance is under the outer root. Parent executes allowed runner queries and tests. Do not read private ledger/index directly. No bypass, cloud calls, deployments, approval or credentials. In Discovery remain neutral; implementation requires actual G0–G3 approvals and a ready story.

# Observability Testing

**Owner role:** `observability-engineer` (read-only specialist); parent coordinates permitted implementers. **Stage:** G2/G3 test design / G4–G6 review.

Read [full procedure](references/full-procedure.md) and the project-specific approved scope. Create positive and negative cases: start/success/failure, metrics unknown vs zero, original exception preserved, stable ID on retries, duplicates/out-of-order, cancellation/reconciliation, outage/fail-open or fail-closed approved behavior, retention/redaction/authorization, alerts. Use synthetic data and permitted local checks. Require independent QA and operator evidence for deployed behavior; mocks are not cloud certification.

**Outputs:** Return pass/fail/skip with test IDs, observed artifacts and gaps; recommend hold on missing required evidence. Never write protected evidence/approval records.

Follow CLAUDE.md, context plan, selected profile and human approval policy. Use only actual evidence; no invented capabilities, dependencies or test results.
