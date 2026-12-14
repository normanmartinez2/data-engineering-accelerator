# Observability acceptance — human review criteria, no new gates

These checks complement existing G0–G6. They are NOT implemented as a new deterministic gate validator. Map applicable requirements and tests into existing FR/TC/story/ADR artifacts and record actual evidence through existing human review flows. For each pipeline require minimum logging coverage or an explicitly reviewed exception/gap. Never edit protected gates/evidence records or fabricate approvals.

| Stage | Required consideration / evidence |
|---|---|
| Global Discovery / G0 | Authorized sources, operational/audit requirements, existing services, volume, privacy, SLA, open gaps and owners |
| G1 | Testable observability requirements and acceptance, traceable to confirmed evidence; scoped exclusions reviewed |
| Inception / G2 | Proposed/reviewed architecture and event contract; provider choice justified, access, retention, correlation, failure policy, threat model, native event coverage and limitations |
| G3 | Ready stories, dependency on existing/proposed operational sink, test cases and reviewed validation plan; physical checks by operator |
| G4 | Implementation per approved story; actual local tests, sanitized start/success/failure events, IDs/attempts, metric correctness, redaction, duplicate/retry/out-of-order/cancellation handling and failure policy; independent QA/DEV evidence as required |
| G5 | Reconciliation with native evidence; verify alerting/retention/access and business acceptance where required; missing physical evidence is blocker, not mock success |
| G6 | Runbook, ownership, incident/replay procedure, rollback/release evidence, approved operational monitoring and promotion |

Minimum for every new pipeline unless documented and reviewed otherwise: stable run/correlation IDs, start and terminal state (or native reconciliation), UTC, component/environment, relevant counts/duration/error code, no sensitive payload, declared retry/failure semantics. Use common schema as baseline and justify deviations/extensions. Tests should include invalid event schema, missing vs zero metric, duplicate event retry, lost terminal event, logging outage, original exception preservation, unauthorized read/write and retention. Unit/mock tests do not certify cloud runtime or IAM. No universal SDK, collector, dashboards or live incident access ships with RC9.2.
