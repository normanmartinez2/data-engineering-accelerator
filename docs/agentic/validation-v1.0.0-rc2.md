# Validation report — v1.0.0-rc2

**Release Candidate: Engineering Hardening & Runtime Certification.** Status: local engineering verification passed; physical runtime/cloud/native Claude Code certification NOT achieved. No deployment, GitHub push, human gate or final release authorization. Derived from the original 516-file RC1 ZIP; original remains intact. Draw.io is deferred as an optional feature, not part of this hardening release.

## Observed environment and tests
Linux, Python 3.13.5, OpenJDK 21, pytest 9.0.2 (diagnostic environment outside declared pytest 8.x target), boto3, nbformat installed. PySpark, PyArrow, Delta Spark, Python 3.11, Java 17, Terraform and Claude Code unavailable. `uv python install 3.11` failed because GitHub DNS resolution was unavailable; did not change global runtime. This is not a Windows or target-runtime certification.

| Actual run | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Factory pytest -ra | 236 | 6 | 0 |
| Generated AWS Glue | 184 | 8 | 0 |
| Generated Azure Databricks | 185 | 8 | 0 |
| Generated Fabric | 193 | 7 | 0 |
| Generated Azure Native | 196 | 7 | 0 |

Factory skips: five Spark and one PyArrow test. Selected profiles contain additional physical runtime tests. Test suites overlap, not unique test totals. Targeted hardening/guard/evidence tests: 66 passed, 0 failed. Factory profile structural validation and hook smoke (four synthetic subprocess cases) passed. Workflow YAML parsed; actual GitHub runner behavior not exercised. Bounded source scanner found no matches in the RC2 source scan; not a complete secret audit or vulnerability scan.

## F10 — evidence audit and Windows blocker
The original RC1 evidence ZIP independently passes the RC1 audit in this Linux environment (exit 0). RC1 already hashes binary bytes. The exact reported Windows failure has not been reproduced; no confirmed root cause. RC2 publishes finalized binary spool bytes, fsyncs before hashing, emits exact profile/file and expected/observed hash, uses LF for generated project text and preserves log bytes in Git. It does NOT accept normalized text as equivalent evidence. Actual positive/negative outcomes:

| Command / scenario | Observed outcome |
|---|---|
| RC2 release_check matrix --tier local | exit 0; all four generated projects passed |
| RC2 release_check audit on original output | exit 0 |
| evidence_archive, extract, release_check audit | exit 0 |
| Modify aws-glue/pytest.log in a separate copy | exit 2, exact log hash mismatch |
| Alter selected source manifest in another copy | exit 2, source binding mismatch |
| CRLF copy/ZIP test; normalization mutation | byte-preserving copies pass; normalization rejected |
| runtime matrix | exit 2; all four profiles blocked before Spark execution |

The audit re-reads each SQLite database, compares exact record-level expected values, rechecks log/build bytes, checks pytest summaries and both inspection/replay receipts, reconstructs the deterministic selected project and compares source hashes. The current post-run validation report alone is excluded from that source binding to avoid circularity. Old RC1 proofs require RC1 audit. Full rewritten evidence is not cryptographically authenticated by SHA-256; local evidence remains unsigned. The new CI attestation job is configured, not executed. See the separate evidence ZIP and `docs/agentic/history/rc2-verification-summary.json` for actual outputs.

## Findings and disposition
| Finding | RC2 disposition |
|---|---|
| F1: heuristic shell and secret bypass | Central policy rejects additional direct secret paths, inline interpreter commands and heredocs; regression tests pass. Not a sandbox; arbitrary scripts, SDKs and search tools require external controls. |
| F2: undeclared boto3 | Factory verification extra + explicit preflight; generated AWS keeps boto3, Azure does not. Missing package is reported by name before execution. |
| F3: Python 3.11 strict | Factory/tooling metadata allows 3.11–3.13; tested locally on 3.13.5 only for RC2. Physical baseline still 3.11/Java 17. Windows/Linux compatibility workflow configured. |
| F4: inherited tools | All eight agents have explicit tools; QA/security and planning/design roles read-only, authorized parent/human applies proposals. Native behavior unverified. |
| F5: unsigned proof | Archive audit and source binding added; GitHub provenance job only on manually invoked main after successful matrix; no actual signing observed. |
| F6: bounded SQLite | Retained bounded semantics; non-Retail probe exposes fixed aggregate field names and confirms basic generality. Not production distributed runtime. |
| F7: history in bootstrap | Removed old active version-specific instructions, archived previous CLAUDE.md and guides. |
| F8: supply chain | All existing workflow action refs pinned to full commits; added bounded secret scan, pip-audit/CycloneDX workflow and resolved dependency inventory. Remote scans/SBOM, hash-pinned dependency locks and attestation remain pending. |
| F9: intentionally incomplete templates | No change. |
| F10: legitimate Windows audit failure | Improved binary capture, diagnostics, roundtrip and tamper tests locally. Must reproduce original scenario and validate RC2 in Windows before closure. |

## Non-Retail probe (observed)
`docs/agentic/examples/mining-pilot/` has three sources and five pipelines: equipment SCD2, sensor upsert, maintenance upsert and two historical aggregates. Two batches and replay executed with physical SQLite; an invalid third batch (unknown equipment) was rejected with rollback and watermark remained 2. Two equipment versions, two maintenance records, two readings. North/south costs 12000/8000 minor units, vibration sums 250/350 milli-units; no new native processing engine. The existing generic aggregate names remain `revenue_minor` and `order_count`, so production domain naming needs improvement. No MTBF, availability, anomaly detection, unit conversion, streaming, native Claude delivery exercise or full G0–G6 certification. Actual state recorded in `docs/agentic/history/rc2-mining-observed.json`.

## Platform review and blocked certification
Selected static inspection of AWS Glue entrypoint/deploy workflow, Databricks Unity Catalog Terraform/Bundle/Delta MERGE, Fabric/Synapse notebook and release assets. Existing Terraform and shared transformation bytes preserved. No exhaustive line-by-line provider audit; no provider schema validation, Terraform fmt/init/validate, authenticated Bundle validate, Fabric API import, ADF connectivity or cloud calls. The AWS shared Orders reference is still a local Parquet lab and not an AWS Glue deployed job. Databricks Delta publication commits per table, not a distributed transaction; the runtime tier now invokes its incremental laboratory and inventories outputs, but runtime unavailable. Fabric/Synapse actual identities, permissions, private networking, runtime compatibility, and provider/API contracts remain deployment prerequisites. No cloud parity claim. `release_check matrix --tier runtime` actually returned exit 2: AWS missing pyspark, pyarrow; three Azure profiles also missing delta-spark. Python 3.11/Java 17 and Terraform absent as independent blockers.

## Release decision
GO local synthetic experimentation; conditional internal prototype; NO-GO for v1.0 Final and production until target physical runtimes, Windows evidence audit, real Claude native skill/subagent/hook dispatch, cloud deployments, independent QA/operational review and external release approval. No additional platform or agent/skill created. No measured time/token productivity benefit. No license/IP ownership decision. CI jobs must be run on trusted infrastructure and findings remediated before claiming signed provenance or supply-chain certification. Verify target versions and dependencies independently.
