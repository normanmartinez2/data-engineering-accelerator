# RC8 — Shared Core & Unified Project Workspace: validation

## Scope

Source: exact uploaded `data-engineering-accelerator-v1.0-rc7-full(1).zip`. Preserve RC7 bootstrap and RC6 KB corrections. `scripts/project_kb.py`, `tests/unit/test_project_kb.py`, `config/knowledge.yaml` were compared byte-for-byte with the uploaded archive and are unchanged. No actual customer data or credentials were used. No GitHub publication, cloud resources, real gates or DEV runs were created.

## Observed checks

- Linux, Python 3.13.5, PyYAML 6, SQLite FTS5, pytest, boto3 and nbformat available. Factory profile structural validation, security-policy compiler consistency and bootstrap doctor passed; direct hook smoke probes passed (not native Claude Desktop certification).
- Initial directed RC8 lifecycle + RC7 bootstrap run: 16 passed in 207.55 seconds. This was an intermediate implementation run, not the final release regression.
- Final directed extension/drift/rollback subset: 3 passed, 7 deselected in 55.88 seconds, including actual generated-project pytest verification for registered native extensions.
- Initial full attempt detected four Control Center failures caused by an obsolete path-rewrite string. Fixed the integration without disabling tests; rerun Control Center: 6 passed in 6.78 seconds. Superseded attempt was stopped; not counted as a final regression.
- Actual RC7 archive extracted independently; original RC7 CLI generated synthetic Discovery and Azure Native implementation projects. RC8 adoption preview and confirm completed; version pinned, unrelated private file retained; implementation flagged for human revalidation. Generated Discovery CLI `start` also executed successfully. This was manual local evidence, separate from pytest counts.
- Chromium headless opened the HTML content and navigated Shared Workspace and Activation, generated PowerShell commands for the same project path, no page JavaScript errors observed. Direct local-file UX and native Desktop not certified.

## Full regression

Final full regression: **356 passed, 0 failed, 6 skipped (362 collected), 447.24 seconds (7m 27s)**. Command: `python -m pytest -q -rs -p no:randomly --tb=short --durations=10`. Five skips are optional PySpark tests; one is optional PyArrow. All ten RC8 lifecycle cases passed in this final run. The existing CI matrix covers Windows/Linux/macOS and Python 3.11–3.13 in configuration only; it has not been run on GitHub in this task.

## Design decisions and limitations

- Versioned **local projection** rather than a live shared filesystem or independent installed Python core; core agents/skills/scripts are materialized locally so Claude Code can discover native definitions. The lock binds to a version and SHA-256 inventory, not a signed package. Keep releases physically independent and immutable. No plugin/marketplace/Codex adapter or cloud MCP in RC8.
- Activation, update, adoption, extension registration and maintenance application require explicit human CLI preview and confirmation. Skills are manual interface/advisory layers. Native Desktop may need a restart in the same project after changes; no guarantee of live reload. Old separate-destination activation/wizard retained for compatibility.
- Activation preserves existing project files including Git, private KB and extensions, stages a reviewed implementation and rejects conflicts. It does not merge separate existing RC7 Discovery/implementation folders. Update only projects supported managed assets; profile contract/KB config changes and legacy drift require manual migration. No automatic runtime, business code, IaC, dependency or CI migration. Lock version is the shared release version, not the generated package's runtime dependency version.
- Transaction journal and per-file atomic replacement with rollback on ordinary exception; not atomic across the whole filesystem. Exclusive access and independent backup required. Abrupt termination needs human recovery from journal and backup. No automatic downgrade or crash recovery. Staging and backups may temporarily contain reviewed private data in local user-owned temporary directories. Set OS access controls and review backups.
- Local agents are registered as fixed read-only tools, skills are manual, `local-` names cannot override core. Human reviews entire Markdown; policy and hook are heuristic guards, not an OS sandbox or identity system. Factory maintenance opens a separate checkout with local marker; scoped text proposals only, no relaxation of the guard. Sensitive core/security/gate changes continue to require independent human review and patches. Human must validate source and publish a new release from a clean approved checkout; no remote automation.
- Implementation upgrades block increment gate checks and DEV prepare until explicit human revalidation attestation. The attestation records a real reviewer and evidence reference supplied by the human; it does not authenticate or verify external evidence, create gate approvals or grant DEV access. Human must re-review impacted gates, authorization, QA evidence and CI. No native Desktop, actual cloud, physical Spark/Delta/Parquet, production, or remote CI certification.
- Current validation report is post-run evidence in factory only, not part of the projected inventory or release-lock hash. Historical RC7/RC6 reports retained. The final ZIP is a release candidate, not an enterprise-certified release.
