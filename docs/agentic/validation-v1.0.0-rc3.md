# Validation report — v1.0.0-RC3

## Scope and release decision
Incremental Cloud-Native Development & Continuous Validation, based on the full RC2 archive. RC3 changes the development lifecycle: separate increments, early DEV readiness, human-scoped execution, continuous story/pipeline/use-case testing, protected independent review and a practical guide. **Local engineering validation passed; native runtime, cloud, native Claude Code and enterprise release certification remain pending.** No cloud credentials used, deployments performed, repository push, or actual human gate approval issued. Synthetic fixtures in tests are not human approvals or cloud evidence.

## Observed local results
Environment: Linux, Python 3.13.5, OpenJDK 21.0.12.1, boto3 and nbformat available; PySpark, PyArrow, Delta Spark, Terraform and Claude CLI unavailable. Python 3.11/Java 17 target physical runtime not available. Windows CI configured, not run remotely. Factory profile validation, central policy/settings match, and four synthetic hook smoke checks passed.

| Suite | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory | 257 | 6 | 0 |
| AWS Glue generated Enterprise project | 202 | 8 | 0 |
| Databricks generated Enterprise project | 204 | 9 | 0 |
| Fabric generated Enterprise project | 211 | 7 | 0 |
| Azure Native generated Enterprise project | 214 | 7 | 0 |

Suites overlap; counts are not additive. New RC3 factory suite: 21 passed. Tests include increment isolation, cycles, context selection, early spike gating, missing DEV readiness, grant expiry and environment changes, confirmation hash, quota, ambiguous submit, receipt integrity, story review, stale artifacts, new failed attempt, local-only plan, four mocked provider transports, invalid binding/identity and protection of human ledgers. The Databricks Bronze physical test was skipped due to missing PySpark. The notebook and candidate are supplied but not proven in a live workspace.

## Actual executed commands

- `python -m scripts.profile validate` — PASS.
- `python -m scripts.security_policy` — PASS.
- `python -m scripts.claude_preflight` — 4 synthetic checks passed, not native Claude.
- `python -m pytest -q tests/unit/test_rc3_increment.py` — 21 passed.
- `python -m pytest -ra` — 257 passed, 6 skipped.
- `python -m scripts.release_check matrix --tier local --destination /tmp/rc3-final-proof` — PASS all four profiles.
- `python -m scripts.release_check audit --destination /tmp/rc3-final-proof` — PASS, source binding and artifact integrity rechecked.
- `python -m scripts.evidence_archive --source /tmp/rc3-final-proof --output ...` — 74-file ZIP, successfully extracted and audited again.
- `python -m scripts.release_check matrix --tier runtime --destination /tmp/rc3-runtime` — blocked for all profiles by missing Spark/PyArrow/Delta dependencies (no physical certification).

An earlier local matrix had all profile tests pass but audit rejected AWS source binding because implementation/doc changes were made during the run; the final frozen-source matrix and extracted archive audit passed. This is expected rejection of stale evidence, not a bypass. A separate generated Standard Databricks project was used to exercise the tutorial CLI: initialize, create two increments and a dependency, list, context G0 (no missing paths), profile build, preflight. Empty G0 and unconfigured DEV rejected with exit 2 as expected. The wheel retains the existing reference component version, distinct from accelerator RC3 version; reviewed artifact SHA-256, not the filename version alone, is required.

## Actual local data
All four generated projects executed the existing three Retail batches and replay through the common SQLite engine. Independent record checks, artifact rebuilds, source binding and evidence hashes passed. Three orders, 4250 minor units, watermark 3. Logical state SHA-256 `ab033fe932af307e6ebebc5cc957958de2d4ee8f1c384f1548e20845e6b29bd6`. Physical SQLite SHA-256 `1b30466c0ba5c64d1e56874a689e5b89a4460913492352eb83f2bafa6a26f85b`. Evidence pack includes actual SQLite data, logs and build artifacts, not physical cloud execution or signed attestation.

## RC3 maturity and limitations

| Workstream | Delivered | Pending |
|---|---|---|
| Increment management | Independent workpacks, foundation, dependency graph, scoped validators and context | Real parallel project pilot; automatic impact analysis is not implemented |
| DEV enablement | Human-reviewed readiness and time/run-bounded grants, early spike | Actual infra, networking, permissions and cost controls |
| DEV adapters | Existing workload submit/observe with selected profile and receipt chain; transport fixtures passed | Actual identity/API/workload execution in all four services |
| Story QA | Unit and three DEV levels; independent review hashes, stale-source check, reviewed dependency check | Live physical evidence; QA report business meaning and reviewer identity are human-controlled |
| Databricks Bronze | Dedicated synthetic candidate, notebook, read-only independent QA | Spark/Delta and real job execution; new per-story Silver/Gold deployment assets must be created during the pilot |
| Security | Agent/operator separation, protected records, guard tests | Native Claude hook/tool behavior, OS isolation, real IAM/RBAC and review identity verification |
| CI/CD | Existing regression and Windows/Linux hook job extended with RC3 tests | Remote CI execution, authorized publishing and managed cloud deploy automation |
| Release | G5 optional required UAT review; G6 readiness separate from promotion | Actual UAT/PROD promotion is explicitly outside broker |

No automatic publishing/import, raw log retrieval, arbitrary cloud data queries, UAT/PROD execution or autonomous Claude cloud calls. The operator publishes reviewed artifacts and records their exact deployment reference. Plan hashes do not attest actual deployed bytes. Receipts are unsigned and not an authentication mechanism; keep independent trusted QA records. The run quota is not a monetary budget or a complete provider concurrency control. The hook is not a sandbox. Local tests, mocked receipts, source integrity, and physical SQLite parity do not demonstrate native cloud runtime parity. No new agents, skills or platform profiles. Legacy root workpack files retained for compatibility; RC3 gate CLI is increment-scoped. The previous technical guide is archived; some older historical/reference procedures retain their original scope. Follow the new canonical practical guide and incremental DEV contract for RC3.
