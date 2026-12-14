# RC7 — Project Bootstrap: validation and release notes

## Scope and input

Based on the user-supplied corrected RC6 archive (`data-engineering-accelerator-v1.0-rc6-full(1).zip`). The source `scripts/project_kb.py` and its test module are byte-identical to that archive; both RC6 corrections are retained. The source archive contained a Git directory and pytest cache; the RC7 release contains neither. No customer data, private ledger/index, credentials, virtual environment or cloud resource is added.

## User-provided Windows evidence (RC6, not an RC7 test run)

Windows / Python 3.14.6 / pytest 9.1.1: **338 passed, 1 failed, 7 skipped**, 1315.01 s. The failing outer test was `test_native_source_parity_and_release_definition`, whose Azure Native child failed `test_notebook_templates` due to missing `nbformat`. Five PySpark tests, one optional notebook and one PyArrow test skipped. No failure in the corrected Knowledge Base was reported. Python 3.14 remains outside the declared Python 3.11–3.13 factory range; physical runtime remains Python 3.11.

RC7 adds `nbformat>=5,<6` to the `test` extra (already part of `verification`), requires it for Azure Native local release preflight when tests are included, and surfaces missing verification dependencies in `/dea-doctor`. Mandatory notebook validation has not been skipped or weakened. Installing the release alone does not install dependencies: a human should install `.[verification]` in a supported factory environment before the full suite.

## Observed local RC7 tests

Environment: Linux, Python 3.13.5, pytest 9.0.2 (preinstalled; outside declared pytest 8.x package extra), PyYAML 6.0.3, nbformat 5.10.4, boto3 1.43.18. No PySpark or PyArrow. No native Claude CLI or Desktop available in this environment. No cloud calls, remote publishing or actual managed runtime testing.

- Factory profile structure and centralized security policy/settings consistency passed. Four direct hook subprocess probes passed via doctor.
- Six new Bootstrap tests cover plan/confirmation mismatch, existing destination protection, path and workspace restrictions, neutral export and read-only briefing, doctor/guard, implementation state, and package version/dependency declarations.
- Real CLI smoke: preview and create of an assessment-only neutral project in a temporary parent with spaces; doctor ready; start returns neutral profile, zero KB sources, zero implementation assets, no Git initialization. The generated workspace was opened as a separate CLI process. This does not certify native Desktop session dispatch.
- HTML: 59 modules, Bootstrap lesson and command generation, consistent Discovery/implementation paths, Control Center connected guide with read-only project fields; DOM interaction tested in Chromium via supplied HTML content, no JavaScript errors observed. Browser navigation to local files/localhost was blocked by the test environment's administrator policy; actual file URL opening/persistent browser storage not certified.
- Initial regression attempt: 342 passed, 4 failed, 6 skipped (259.84 s). The four failures were stale hard-coded expected selected-profile skill counts (36/37 rather than 39/40); the tests were corrected to reflect the three new common skills. No validation was removed. The corrected RC7 source/test snapshot was rerun in a separate clean local copy.

**Final clean-copy regression: 346 passed, 6 skipped, 0 failed in 281.65 s (4:41), exit code 0.** Executed `python -m pytest -q -rs -p no:randomly --tb=short --durations=10`. Five skips are PySpark unavailable and one is PyArrow unavailable. Azure Native source parity and notebook checks passed; all six Bootstrap tests and the Knowledge Base suite passed. This is a local Linux execution, not Windows/macOS or Claude Desktop certification.

## Remaining verification and decisions

- Claude Desktop Code native smoke test is required on a real Windows/macOS station: verify trusted local factory, three manual skills, actual project settings and hook dispatch; preview/confirm create, open separate local customer session, run doctor/start. A direct subprocess hook test is not certification of native hook loading.
- The Windows/macOS/Linux Python 3.11–3.13 CI matrix is configured but not executed remotely here. Run the full suite in the supported Windows environment; the supplied Python 3.14 regression is useful evidence but not support certification. Optional Spark/Delta/Parquet, cloud and physical runtime certification remain pending.
- Wizard and Control Center retained as optional compatibility routes. Bootstrap creates neutral Discovery only, reuses the factory initializer; direct known-profile setup and human-only activation remain CLI/wizard functions. No automatic Git, installs, profile activation, gate approval or deployment. Confirmation digest binds the reviewed preview parameters/inventory, not human identity or an immutable signature of every exported byte. If I/O fails after destination reservation, human inspection is required; never overwrite/retry in that directory.
- Existing project identity records reused; no duplicate project schema. Default CI/CD and infrastructure pending, delivery manual; users review these before creation. Factory Maintenance Mode and plugin packaging remain out of RC7 scope. Existing guardrails are retained and new Bootstrap script/test protected; no new bypass or permission grants.
- Release candidate only. No commit, push or release tag performed against the user's repository.
