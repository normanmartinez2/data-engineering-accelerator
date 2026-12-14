---
name: analyze-source-system
description: Specify source entities, connectivity, semantics, volumes and constraints.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Analyze Source System

**Role / stage:** **Owner role:** `data-engineer`. **Stage:** G2.

**Inputs:** G1 approved; requirements, source specifications and approved samples.

## Execute
1. Identify source owner, entity, format, authentication method without secrets, volume, frequency, schema, keys, change semantics, extraction mode and data classification. Identify access and replay risks. Separate source system facts from ingestion design choices; use synthetic samples only unless approved.
2. Check: All source datasets have requirement refs and contract details or documented gaps; no fabricated volumes or access.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): datasets.yaml (source entries); source-inventory.md. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
