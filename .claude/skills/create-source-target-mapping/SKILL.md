---
name: create-source-target-mapping
description: Define field-level Bronze/Silver/Gold mappings and transformation semantics.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create Source Target Mapping

**Role / stage:** **Owner role:** `data-engineer`. **Stage:** G2.

**Inputs:** requirements.yaml; rules.yaml; datasets.yaml.

## Execute
1. Map each source field to target field; specify types, rule IDs, expressions/semantics, nulls, joins, duplicate precedence and rejection behavior. For Gold include grain, aggregation, currency/timezone and reconciliation. Link each mapping to dataset IDs and rules. Identify gaps and validate against source/target schema.
2. Check: All mapped fields exist in contracts or are explicitly derived; no implicit lossy casts, unstated defaults or guessed business rules.

**Outputs / checks:** Write or update the following in the active workpack (default `docs/project/increments/<INC-ID>/`): mappings.yaml; update datasets.yaml. Use `docs/agentic/templates/` and `docs/agentic/artifact-catalog.md` as contracts. Preserve IDs and existing human decisions.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
