---
name: discovery-assessment
description: Assess original discovery inputs and classify gaps before requirements work.
---
# Discovery Assessment

**Role / stage:** **Owner role:** `business-analyst`. **Stage:** Global Discovery (neutral workspace) or increment G0.

**Inputs:** approved source access; docs/discovery/inputs/; architecture documents.

## Execute
1. Register each source with SRC document ID, filename, version and access scope. Extract objectives, boundaries, constraints, stakeholders, data sources and rules with exact locators. Compare documents and identify contradictions. Ask the owner about missing inputs; mark blocked if inaccessible. Classify gaps by blocking/high/non-blocking/future and identify owner and affected work.
2. Check: All substantive findings cite a source or are explicitly marked proposed; no demo assumptions; no implementation.

**Global Discovery:** When `workspace: discovery`, draft `docs/project/foundation/inception.yaml`, the foundation narratives, roadmap and project status. Identify potential use cases and alternatives before proposing technology. Use `docs/agentic/project-inception-guide.md`; never create increments or approve the review.

**Outputs / checks (increment G0 only):** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): sources.yaml, gaps.yaml; discovery-assessment.md. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
