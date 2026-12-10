---
name: data-profiling
description: Profile authorized data samples or Spark DataFrames without exposing raw sensitive values.
---
# data-profiling

## Purpose and invocation
Profile authorized data samples or Spark DataFrames without exposing raw sensitive values. Invoke when the selected activity is needed, not as an unconditional stage action.

## Ownership and stage
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer, security-reviewer.
- Stage: G2; G0 limited source assessment when authorized.

## Inputs and preconditions
Authorized source/fixture, DOC/DS references, expected schema, key candidates, data classification and sampling constraints.

Permission to read exact data; no real PII or secrets in assistant context. Obtain approval before accessing cloud data or opening paid sessions.
Read `AGENTS.md`, applicable scoped instructions, `docs/agentic/agentic-sdlc-playbook.md`, `artifact-catalog.md` and the active workpack. Treat example requirements as synthetic.

## Procedure
1. Record source version, schema, grain, sampling method, sample limit, data size, UTC assumptions and classification. Prefer authorized synthetic or sanitized local fixtures.
2. Run python -m scripts.profile_data <path> --key <column> --limit 10000 --output <new-report.json> (CSV/JSON/JSONL or optional Parquet). For larger data use profile_spark(df, columns=approved_columns); this emits aggregate counts and approximate distinct only.
3. Review observed families, missing columns, nulls/blanks, uniqueness, duplicate key excess and schema drift. Use approved predicates for validity; evaluate distribution/skew/join key candidates via aggregate queries. Do not report raw categories or sensitive values.
4. For nonsensitive approved numeric measures only, use numeric_summary(..., authorized=True) for min/max/mean/stddev/quartiles; do not equate inferred type or candidate PII to confirmed classification.
5. Explain observations versus hypotheses, sampling bias and unknowns. Register gaps and proposed quality rules; only business owner can approve thresholds. QA independently reviews reproducibility.

## Outputs
docs/project/profiling/<dataset>-profile.json and narrative Markdown; updated source inventory/gaps only when scoped.

## Validation and acceptance
Bounded sampling, no raw values, no hidden credentials, type/missing/duplicate metrics reproducible; flag approximate counts, empty data and untested formats. Do not use profile as acceptance.

## Error handling and restrictions
If required information, permission or runtime is unavailable, stop the affected action, report the exact blocker and record a gap or test status; do not fabricate results. Never overwrite unrelated files, self-approve, deploy to any cloud, run Terraform apply/destroy, expose secrets or push. Request a human decision on scope/design/approval changes. Return changed files, commands and evidence, risks and next step.

## Dependencies
analyze-source-system; next create-data-contract, create-exploration-notebook, create-source-target-mapping.

## Example invocation
Codex `$data-profiling` / Claude Code `/data-profiling`: Profile data/samples/customers.csv with key customer_id, identify missing IDs and duplicate candidates, use synthetic fixture only.

## Definition of Done
Required artifacts exist, references resolve, applicable validation was actually run or limitations recorded, human review is requested, and no unrelated files or approvals changed.

Read [detailed guidance](references/practice.md) before executing.


## v0.5 platform boundary
Read `config/project-profile.yaml`, the active profile README and `docs/standards/platform-boundaries.md`. In a factory, initialize a project before provider work. In a project run `python -m scripts.profile skills --gate G4` (actual gate as applicable). Preserve provider-neutral business specifications. Use only selected-profile assets and skills; no fallback. Starter profiles allow reviewed engineering implementation/local checks but not cloud deployment until real definitions and evidence are approved. Do not install external skills or self-approve.
