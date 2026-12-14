---
name: review-definition-of-done
description: Review implementation evidence and Definition of Done before acceptance.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Review Definition Of Done

**Role / stage:** **Owner role:** `qa-engineer`. **Stage:** G4/G5.

**Inputs:** approved story; code diff; test evidence; security findings.

## Execute
1. Check acceptance criteria against actual test runs, data reconciliation, replay, security, documentation, CI and operational readiness. Record command/date/result and references, including skipped or failed tests. Flag deployment and rollback risks. Request reviewer decision; never mark cloud deploy successful without evidence.
2. Check: No critical blockers; tests pass or explicit approved exception; no planned/skipped tests counted as pass; human review required.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): definition-of-done-review.md; evidence.yaml updates. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).

Read selected delivery mode. Group meetings in lightweight, not approvals; enterprise must also provide HLD/LLD/security and operations narratives. Verify real state and runtime-specific evidence.

**RC9.2:** Use observability-testing and acceptance-checklist for applicable requirements; report missing evidence; do not edit protected evidence or approve. See `docs/agentic/observability-guide.md`.
