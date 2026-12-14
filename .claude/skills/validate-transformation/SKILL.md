---
name: validate-transformation
description: Independently verify transformed results, schemas, quality, reconciliation and actual test evidence.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# validate-transformation

**Role / stage:**
- Responsible: `qa-engineer`.
- Supporting/review: data-architect, data-engineer.
- Stage: G4/G5.

**Inputs:** Approved UC, FR/BR, DS/MAP/PL, quality criteria, planned TC, US, implementation, authorized fixtures, expected outputs.

Design and story authorized; QA tests should derive expected behavior from specifications rather than implementation.

## Execute
1. Map each BR and acceptance criterion to a planned independent test. Verify test input, expected outcome and story links. Include invalid cases, boundaries, duplicates, nulls, timestamp and replay behavior.
2. Run local unit, Spark and end-to-end tests with REQUIRE_SPARK=1 for critical validation. Capture commands, commit, timestamp, test logs and actual outcomes; skipped/not executed is not a pass.
3. Check schema names/types/nullability, key uniqueness, validity, quarantine reasons and expected output grain. Use compare_schema or custom explicit checks. Reconcile only according to actual semantics (not necessarily equal row counts for joins/aggregations).
4. For synthetic customer snapshots use reconcile_snapshot/validate_customer_frames, compare counts and Gold expected aggregates; verify dedup winner, rejection reasons and replay via independent tests. Use custom validation for other domains.
5. Record findings and actual evidence in workpack evidence.yaml using existing passed/failed/skipped states; never mark blocked tests passed. Re-run after fixes; stop for human gate review.

**Outputs / checks:** tests/unit or end_to_end, local reports, traceability-report.md and evidence.yaml with actual evidence.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Practical reference](references/practice.md).
