---
name: create-data-pipeline
description: Create a Medallion pipeline. Use for matching repository tasks.
---
# Create a Medallion pipeline

**Role / stage:** data-engineer · G2 design; G4 implementation

**Inputs:** Approved DS/MAP/PL/US, SLA and selected runtime.

## Execute
1. Draw dependency DAG with stage inputs/outputs, format, grain, ownership, success/failure edges, retries and quarantine. Verify no cycles or disconnected targets.
2. Set batch mode/replay semantics, idempotency boundary, run ID and metrics. Reuse shared transforms; implement runtime wiring through selected profile skill.

**Outputs / checks:** Pipeline spec and runtime definition, tests for replay, failure and reconciliation; run metadata validator.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Technical patterns](references/technical-patterns.md).

For metadata-driven incremental design, compile `scripts.pipeline_plan` and use `docs/agentic/capability-driven-engineering.md` on demand; reconcile the manifest with approved PL/DS/MAP/BR IDs. No generated cloud resources.

For Microsoft document/database ingestion or AI Search, load `references/knowledge-foundation.md` on demand. Keep source authorization separate from ingestion identity.
