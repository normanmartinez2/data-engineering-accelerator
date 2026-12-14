---
name: create-implementation-plan
description: Sequence approved vertical slices and establish human approval gates.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create Implementation Plan

**Role / stage:** **Owner role:** `delivery-planner`. **Stage:** G3.

**Inputs:** stories.yaml; dependencies.md; test-cases.yaml; G2 approval.

## Execute
1. Select first slice, order stories topologically, specify deliverables, agent/skill, allowed paths, tests and rollout prerequisites. Define entry/exit criteria, checkpoints, review owners, and rollback. Record assumptions and avoid unsupported time estimates.
2. Check: Every selected story passes Definition of Ready; no unresolved blocking gap; human G3 decision required before coding.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): implementation-plan.md; status.md; stories.yaml readiness updates. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

**RC9.2:** Plan observability components and dependencies, including tests and operator evidence. See `docs/agentic/observability-guide.md`.
