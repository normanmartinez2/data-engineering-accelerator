---
name: architecture-review
description: Review supplied HLD/LLD against requirements and identify architecture gaps.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Architecture Review

**RC4 global discovery:** In neutral discovery, review existing architecture and compare technology options using the reference `foundation/platform-candidates.yaml`, client facts and explicit unknowns. Write a proposal in `foundation/architecture.md` and `inception.yaml`. No active profile, G1 approval or implementation is assumed. The steps below apply only after activation.

**Role / stage:** **Owner role:** `data-architect`. **Stage:** G2.

**Inputs:** G1 approved; architecture inputs; requirements; datasets and mappings.

## Execute
1. Assess active-profile service boundaries, Medallion layers, security, identity/key management, catalog, orchestration, storage format, partitioning, failure recovery, replay, capacity and cost assumptions. Map decisions to requirements, identify contradictions, dependencies and alternatives. Coordinate security/QA review.
2. Check: Record evidence and limitations; no undocumented architecture change; design approval must be explicit.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): architecture-review.md; gaps.yaml updates; proposed ADRs. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

Compile the pipeline graph and assess required capabilities; `--target delta` includes Delta MERGE. Required gaps become approved design/backlog decisions, not assumed coverage.

For an approved incremental DAG, optionally generate an editable Draw.io document with `python -m scripts.drawio_reference --manifest <approved-yaml> --destination <new.drawio>`. Inspect the XML and visually review the file in Draw.io. This helper covers DAGs, not arbitrary architecture diagrams; do not infer missing components.

**RC9.2:** Request observability-design and operational-event-modeling for pipelines; record design and acceptance criteria without approving. See `docs/agentic/observability-guide.md`.
