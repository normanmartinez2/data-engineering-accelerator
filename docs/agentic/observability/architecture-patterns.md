# Observability patterns — candidates, not implemented adapters

Start with the client platform, authorized sources, estimated event volume, retention, search/reporting needs, access model, network boundaries, outage requirements and budget. Verify feature availability, version, licensing, regional support and actual access with the client and official documentation before proposing a final design. Do not claim support just because a provider is named. Reuse existing corporate logging when it satisfies requirements. Select the least complex viable pattern; don't require serverless, a queue or a separate database by default.

| Pattern | When to consider | Design checks |
|---|---|---|
| Native diagnostics + curated historical export | Existing platform has adequate events and export access | Coverage, retention, lag, export ownership, event mapping and reconciliation |
| Project SDK / reusable pipeline publishes directly | Small scope, authorized durable sink or messaging | Auth, timeout, retries, stable event ID, bounded failure policy, no DB credentials in jobs |
| HTTP collector → queue → processor → store | Multiple producers, different runtimes, need decoupling | Auth/TLS, schema, durable 202 only after enqueue, backpressure, retries, dedup, DLQ, monitoring collector itself |
| Corporate logging service | Existing standards/API meet needs | Contract, service owner, isolation, ingestion/query quotas, retention, correlation and gaps |

## Platform candidates

- **AWS Glue:** evaluate native job execution events/CloudWatch, EventBridge delivery coverage and CloudTrail audit; supplement with job instrumentation where required. Candidate SQS/Lambda ingestion and DynamoDB, RDS or S3 archive, or existing service. IAM roles, private networking, encryption, retry/dedup and missing terminal events must be reviewed. No direct cloud calls by Claude.
- **Azure Native / ADF:** consider native pipeline/activity/trigger diagnostics via Azure Monitor and authorized export. For explicit events, reusable pipeline with Web Activity or other authorized integration to approved endpoint, pass parent pipeline run ID; ensure logging failure branch preserves original pipeline failure. Candidate Function, Service Bus/Event Hubs, Cosmos DB, Azure SQL/SQL Server, Azure Tables or ADLS. Verify identity support, endpoint/network, actual connector metrics and cancellation coverage. No Function or reusable logging pipeline ships with this release.
- **Azure Databricks:** consider job/task context, native run/system/audit tables if enabled, and project-specific driver-side Python logging or platform integration; avoid per-row Spark network calls. Propagate orchestration IDs (e.g. ADF), preserve notebook/job failure; choose independent operational store if outage diagnosis requires it. Candidate existing Azure service or Delta history with explicit availability tradeoff. Verify workspace/runtime/security and connectivity.
- **Microsoft Fabric:** assess Workspace Monitoring or native execution evidence if available, pipeline/notebook instrumentation and supported identities/network; consider authorized OneLake/Delta/Eventhouse or existing external ingestion/storage. Verify capacity, feature availability, retention and permitted API access; no assumed connector or service.

## Storage decision

Evaluate existing SQL for relational query/reporting; document/key-value stores (Cosmos DB/DynamoDB/Tables) for event access by correlation or time subject to indexing/partitioning; object storage for longer history and analytical scans; lakehouse tables for integrated analysis, but consider independence from monitored runtime. Estimate events/day, event size, peak requests, retention, index/partition cost, query paths, encryption and deletion. Choose one store initially if adequate; hot/archive optional. No prebuilt persistence adapter ships.

## Reliability and security

Append-only logical events with authorized deletion/retention; use idempotent event ID stable across transport retries, distinct attempts and provider IDs, UTC times plus arrival time, duplicates/out-of-order handling, terminal reconciliation against native events. Separate telemetry failure from business failure: choose fail-open or fail-closed according to approved criticality; fail-open must surface lost/late events, not hide them. For mandatory audit establish durable evidence before authorized action as required, using authoritative audit service; application logging alone is not audit proof. DLQ/replay only by authorized operator. Least privilege producer write/publish only, processor scoped store access, readers separate, redaction/no raw payloads or credentials, retention and access audit. Never log exception objects indiscriminately; sanitize error code/summary. Unknown metrics omitted/null, not invented zeros. OpenTelemetry/OpenLineage mapping may be evaluated; no compliance claimed.
