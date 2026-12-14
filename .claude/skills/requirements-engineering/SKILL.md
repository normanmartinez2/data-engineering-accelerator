---
name: requirements-engineering
description: Convert discovery evidence into atomic, verifiable requirements.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Requirements Engineering

**Role / stage:** **Owner role:** `business-analyst`. **Stage:** G1.

**Inputs:** G0 approved; sources.yaml; gaps.yaml; approved inputs.

## Execute
1. Split scope into functional and non-functional requirements with stable FR/NFR IDs. Record source references, owner, measurable acceptance criteria, status and gaps. Separate explicitly stated facts from derived proposals. Link requirements to relevant source evidence and request human resolution.
2. Check: No invented thresholds; each approved requirement has source, owner and testable acceptance criteria; unresolved blocking gaps prevent gate passage.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): requirements.yaml; requirements-summary.md. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
