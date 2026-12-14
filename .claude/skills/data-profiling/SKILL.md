---
name: data-profiling
description: Profile authorized data samples or Spark DataFrames without exposing raw sensitive values.
---

**RC9 instance scope:** if the outer workspace is bound, use the `project_path` returned by `python -m scripts.instance start`; all project paths below are relative to that child, not the opened root. Run project Python modules with `python -m scripts.instance run scripts.<module> ...` (tests: `python -m scripts.instance run pytest ...`). Use explicit child paths for file tools. Human-only commands remain independent. Standalone legacy mode keeps the original commands.

# data-profiling

**Role / stage:**
- Responsible: `data-engineer`.
- Supporting/review: data-architect, qa-engineer, security-reviewer.
- Stage: G2; G0 limited source assessment when authorized.

**Inputs:** Authorized source/fixture, DOC/DS references, expected schema, key candidates, data classification and sampling constraints.

Permission to read exact data; no real PII or secrets in assistant context. Obtain approval before accessing cloud data or opening paid sessions.

## Execute
1. Record source version, schema, grain, sampling method, sample limit, data size, UTC assumptions and classification. Prefer authorized synthetic or sanitized local fixtures.
2. Run python -m scripts.profile_data <path> --key <column> --limit 10000 --output <new-report.json> (CSV/JSON/JSONL or optional Parquet). For larger data use profile_spark(df, columns=approved_columns); this emits aggregate counts and approximate distinct only.
3. Review observed families, missing columns, nulls/blanks, uniqueness, duplicate key excess and schema drift. Use approved predicates for validity; evaluate distribution/skew/join key candidates via aggregate queries. Do not report raw categories or sensitive values.
4. For nonsensitive approved numeric measures only, use numeric_summary(..., authorized=True) for min/max/mean/stddev/quartiles; do not equate inferred type or candidate PII to confirmed classification.
5. Explain observations versus hypotheses, sampling bias and unknowns. Register gaps and proposed quality rules; only business owner can approve thresholds. QA independently reviews reproducibility.

**Outputs / checks:** docs/project/increments/<INC-ID>/profiling/<dataset>-profile.json and narrative Markdown; updated source inventory/gaps only when scoped.

Follow root/scoped CLAUDE.md and context plan. G2 is design; production implementation requires G0–G3 and an authorized story. Preserve approvals, use only selected profile, report actual failures/skips, no cloud writes or self-approval. Stop on missing inputs.

On demand: [previous detailed procedure](references/full-procedure.md) (v0.5 reference; current guardrails take precedence). [Practical reference](references/practice.md).
