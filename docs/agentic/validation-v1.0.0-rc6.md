# Validation — v1.0.0-rc6

## Observed local results

Environment: Linux, Python 3.13.5, pytest 9.0.2 (different from the project-pinned pytest 8 range). Synthetic fixtures, no customer data, no cloud credentials or live cloud calls.

| Check | Observed result |
|---|---|
| Initial full pytest suite | 326 passed, 9 failed, 6 skipped (341 collected) |
| Targeted regression rerun after final HTML and profile count corrections | 10 passed, including all 9 prior failures |
| Additional KB-to-DEV integration test | 1 passed: approved KB patch blocks G3 and DEV prepare, cancellation restores prior readiness |
| KB unit tests in initial suite | 20 passed, including optional document parsers |
| Profile registry validation | Passed |
| Claude settings/security policy consistency and preflight smoke checks | Passed locally; not a native Claude session |
| HTML/JavaScript | 58 unique modules; JSON parsed; Node syntax check passed |
| Browser smoke | Chromium set_content: RC6 title, KB module navigation, configuration panel; no page errors observed |

Across the initial suite and targeted rerun, all 335 non-skipped original cases passed at least once; one additional integration test passed separately. This is **not** a single clean final full-suite run. The nine initial failures were five Control Center checks while the renamed HTML was not yet present and four profile checks expecting old skill counts. Six runtime-dependent checks skipped because PySpark/pyarrow were absent. Optional parser tests exercised synthetic PDFs, DOCX, XLSX and PPTX using installed libraries. Direct file navigation was restricted by the browser environment; the smoke test loaded the HTML content instead. Full interaction, persistence, Windows execution and native Claude orchestration remain unverified.

## Limits

RC6 is a local functional MVP, not production certification. No live MCP/mail/chat integration, cloud resource deployment, cloud identity validation, physical Spark/Delta validation or native Claude agent execution was performed. Semantic extraction depends on the user-authorized model; tests use synthetic structured candidates. Credential screening is heuristic. Local file permissions, hooks and hashes are not a security or identity attestation boundary. Human review and sync must run in a separately authorized terminal. No approved gate is granted by the KB. Raw source text, the ledger and the SQLite index stay private and outside Git; customer-approved sanitized project documents can follow ordinary PR governance.
