---
name: validate-transformation
description: Independently verify transformed results, schemas, quality, reconciliation and actual test evidence.
---
# validate-transformation

## Purpose and invocation
Independently verify transformed results, schemas, quality, reconciliation and actual test evidence. Invoke when the selected activity is needed, not as an unconditional stage action.

## Ownership and stage
- Responsible: `qa-engineer`.
- Supporting/review: data-architect, data-engineer.
- Stage: G4/G5.

## Inputs and preconditions
Approved UC, FR/BR, DS/MAP/PL, quality criteria, planned TC, US, implementation, authorized fixtures, expected outputs.

Design and story authorized; QA tests should derive expected behavior from specifications rather than implementation.
Read `AGENTS.md`, applicable scoped instructions, `docs/agentic/agentic-sdlc-playbook.md`, `artifact-catalog.md` and the active workpack. Treat example requirements as synthetic.

## Procedure
1. Map each BR and acceptance criterion to a planned independent test. Verify test input, expected outcome and story links. Include invalid cases, boundaries, duplicates, nulls, timestamp and replay behavior.
2. Run local unit, Spark and end-to-end tests with REQUIRE_SPARK=1 for critical validation. Capture commands, commit, timestamp, test logs and actual outcomes; skipped/not executed is not a pass.
3. Check schema names/types/nullability, key uniqueness, validity, quarantine reasons and expected output grain. Use compare_schema or custom explicit checks. Reconcile only according to actual semantics (not necessarily equal row counts for joins/aggregations).
4. For synthetic customer snapshots use reconcile_snapshot/validate_customer_frames, compare counts and Gold expected aggregates; verify dedup winner, rejection reasons and replay via independent tests. Use custom validation for other domains.
5. Record findings and actual evidence in workpack evidence.yaml using existing passed/failed/skipped states; never mark blocked tests passed. Re-run after fixes; stop for human gate review.

## Outputs
tests/unit or end_to_end, local reports, traceability-report.md and evidence.yaml with actual evidence.

## Validation and acceptance
Tests cover UC/BR/TC, pass/fail recorded, raw+clean/reject semantics correct, independent QA/security review, no fake approvals. Failed critical checks block release.

## Error handling and restrictions
If required information, permission or runtime is unavailable, stop the affected action, report the exact blocker and record a gap or test status; do not fabricate results. Never overwrite unrelated files, self-approve, deploy to any cloud, run Terraform apply/destroy, expose secrets or push. Request a human decision on scope/design/approval changes. Return changed files, commands and evidence, risks and next step.

## Dependencies
generate-test-cases, review-data-quality, validate-traceability, review-definition-of-done.

## Example invocation
Codex `$validate-transformation` / Claude Code `/validate-transformation`: Run synthetic UC-001; verify 6 input, 3 clean, 3 rejected and Gold ES=2/UY=1, C001 winner and reject reasons; report failed or skipped runtime accurately.

## Definition of Done
Required artifacts exist, references resolve, applicable validation was actually run or limitations recorded, human review is requested, and no unrelated files or approvals changed.

Read [detailed guidance](references/practice.md) before executing.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
