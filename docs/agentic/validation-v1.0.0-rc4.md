# Validation report — v1.0.0-RC4

## Scope and verdict
Project Inception & Discovery-Driven Engineering. Built from the exact full RC3 ZIP. RC4 adds neutral project initialization, global discovery, source-backed use-case/technology assessment, reviewed snapshot, isolated activation, linked draft increments and a revised practical guide. Direct RC3 initialization and DEV story workflow preserved. **Local engineering validation passed. Managed cloud, native Claude Code, physical runtime and final enterprise certification remain pending.** No real customer approval, cloud credential or deployment, Git push, or external plugin installation performed.

## Observed results
Linux, Python 3.13.5, pytest 9.0.2, OpenJDK 21.0.12.1. Boto3 and nbformat available. PySpark, PyArrow, Delta Spark, Terraform and Claude CLI unavailable. Target physical Python 3.11/Java 17 not available in this environment. Windows and remote CI not executed.

| Suite | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory | 276 | 6 | 0 |
| New RC4 inception tests (subset of factory) | 19 | 0 | 0 |
| aws-glue generated Enterprise project | 202 | 8 | 0 |
| azure-databricks generated Enterprise project | 204 | 9 | 0 |
| azure-fabric generated Enterprise project | 211 | 7 | 0 |
| azure-native generated Enterprise project | 214 | 7 | 0 |

Suites overlap; do not sum them as unique tests. Skips are not passes. First full regression: one existing CLI test failed because the no-argument diagnostic wording changed. Restored the existing diagnostic prefix, reran targeted tests and final full suite with zero failures.

## Actual executed validations

- Factory profile structure, central security policy/settings equality, 4 synthetic hook checks: passed.
- Neutral CLI initialization and neutral context, status, options, and preflight: passed. No platform, no src/notebooks/pipelines/infrastructure or increment workpacks.
- Four separate neutral-to-profile handoffs, verified actual copied byte hashes, selected provider isolation, empty gate ledgers and zero DEV authorizations, topological draft increment creation and use-case links: passed.
- Rejection of missing/obsolete review, unknown source/use-case refs, blocking gaps, duplicate priorities, invalid technology selection, cycles, unauthorized overwrite, unreviewed content outside scope, assessment-only activation and stale activated catalog: passed.
- Actual practical guide example: 15 commands, including neutral init, validation/context/preflight, review-draft/check, activation dry-run/activation, selected metadata/build/list and G0 context. Empty G0 rejected correctly (no authorized local source registered and missing narrative). A synthetic test review record was used; no actual human approval or Claude session is claimed. Command outputs in `history/rc4-practical-guide-observed.json`.
- `python -m pytest -ra`: final 276 passed, 6 skipped.
- `python -m scripts.release_check matrix --tier local --destination <new-directory>`: all four profiles passed, two builds per profile, verified persisted SQLite records and replay, independent evidence/source binding. Final watermark 3, 3 orders and 4250 minor currency units, identical logical state hash `ab033fe932af307e6ebebc5cc957958de2d4ee8f1c384f1548e20845e6b29bd6`. Local only; this matrix uses the direct selected-profile route. Separate RC4 tests verify the new activation route.
- Strict runtime matrix: all four blocked by dependency preflight (AWS lacks pyspark/pyarrow; Azure also lacks delta-spark). No physical runtime certification. See `history/rc4-runtime-blocked.json`.
- Evidence archive generation performs independent audit of recorded logs, artifacts and SQLite state. Evidence ZIP contains synthetic proof only. SHA-256 integrity is not signed provenance.

## Design decisions and limitations

- Activation creates a NEW implementation directory rather than editing the discovery repository in place. Both share the same logical project identifier. Review original source snapshot and preserve it privately; only approved discovery document paths and foundation/roadmap/status are copied, not Git history, local environments or arbitrary files. No synchronization or automatic reactivation; future global scope changes require an explicit human change process. Destination is reserved exclusively; if a filesystem failure interrupts publication, review incomplete destination before removing it and retry with a new path.
- Assessment-only can stop at recommendations, including unsupported technology; migration/evolution classifications provide discovery guidance, not automated migration or existing-repository import.
- Candidate catalog is descriptive of the factory reference assets, not an actual cloud architecture assessment. Humans validate the suitability, source access, priority, identity and costs. Source authorization declarations and reviewed hash are consistency controls, not authentication or signed approval. Original inputs must be explicitly permitted for AI and copying; the extension/path filter is not secret detection.
- Global inception approval is separate from all seven increment gates. Workpacks remain drafts. Use-case linkage is checked at G1+; story links at G3+. No synthetic case ID is preselected. Direct projects retain RC3 compatibility.
- No new providers, agents or skills. 25 common + 11 provider-specific = 36; eight agents, seven quality gates, 25 existing capabilities. All previous provider pack assets, shared business transformations and Terraform remain byte-identical. DEV operator-mediated execution and pending runtime limitations unchanged from RC3.
- Local Python/PyYAML validation and tests were executed in Linux. PowerShell syntax in the guide, interactive TTY flow, Windows native runtime, real Claude sessions, remote CI and cloud execution not certified. No license/IP decisions or public GitHub changes.
