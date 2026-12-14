---
name: review-data-quality
description: Review data quality and replay. Use for matching repository tasks.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# Review data quality and replay

**Role / stage:** qa-engineer · G5

**Inputs:** Approved DS/BR/TC, actual evidence and output samples authorized for review.

## Execute
1. Check schema, required fields, unique grain, domains, referential integrity, clean + rejected reconciliation and replay. Verify expectations independently; distinguish missing from invalid values and check reason counts.
2. Map each defect to a TC and rule, record threshold/denominator and actual results; flag skipped checks.

**Outputs / checks:** DQ report and evidence with actual counts, failures and blockers.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence).
