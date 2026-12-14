---
name: discovery-assessment
description: Analyze client discovery, identify business use cases and compare technology options from authorized inputs before requirements work.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Discovery Assessment

**Role / stage:** **Owner role:** `business-analyst`. **Stage:** Global Discovery (neutral workspace) or increment G0.

**Inputs:** approved source access; docs/discovery/inputs/; architecture documents.

## Execute
1. Register each source with SRC document ID, filename, version and access scope. Extract objectives, boundaries, constraints, stakeholders, data sources and rules with exact locators. Compare documents and identify contradictions. Ask the owner about missing inputs; mark blocked if inaccessible. Classify gaps by blocking/high/non-blocking/future and identify owner and affected work.
2. Check: All substantive findings cite a source or are explicitly marked proposed; no demo assumptions; no implementation.

**Global Discovery:** When `workspace: discovery`, draft `docs/project/foundation/inception.yaml`, the foundation narratives, roadmap and project status. Identify potential use cases and alternatives before proposing technology. Parent Claude runs the global context planner and `python -m scripts.instance run scripts.inception options` in bound mode (`python -m scripts.inception options` standalone), then compares the actual profile catalog with the client facts; no user CLI required. A read-only delegate requests results from the parent, not extra tools. Use `docs/agentic/project-inception-guide.md`; never create increments or approve the review.

**Outputs / checks (increment G0 only):** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): sources.yaml, gaps.yaml; discovery-assessment.md. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

**RC9.2:** Identify operational logging/audit/SLA/retention requirements using observability-assessment; unresolved requirements become gaps. See `docs/agentic/observability-guide.md`.
