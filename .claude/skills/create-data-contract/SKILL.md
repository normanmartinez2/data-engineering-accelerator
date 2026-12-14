---
name: create-data-contract
description: Create a dataset contract. Use for matching repository tasks.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Create a dataset contract

**Role / stage:** data-architect / data-engineer · G2

**Inputs:** Approved FR/BR/UC, source inventory, grain and profiling facts.

## Execute
1. Define field names/types/nullability, primary/business keys, classification, source lineage, schema version, SLA, quality rules and change policy. Separate observations from contractual commitments.
2. Link DS IDs to requirements/use cases; compare target columns to mapping, catalog and planned tests. Record incompatible changes as ADR/gap; never infer nullability from a small sample.

**Outputs / checks:** datasets.yaml, contract, linked tests; validate workpack and selected metadata.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
