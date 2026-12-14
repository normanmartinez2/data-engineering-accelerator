# Project Setup Wizard — RC9 legacy compatibility

**Legacy external-project compatibility interface only.** RC9 primary flow is `scripts.instance` and `/dea-init` from a single extracted instance; this wizard does not create its internal child. It rejects creation when an instance is already bound. For the recommended Claude Desktop workflow use [DEA Project Bootstrap](docs/agentic/project-bootstrap-guide.md). No wizard required.

**Compatibility path:** for the RC8 single-workspace activation use `scripts.workspace activate` in a human terminal as described in `docs/agentic/shared-workspace-guide.md`. The browser still supports the historical separate-destination activation.

A human-operated browser interface for the actual RC8 project initializer and profile activation. The wizard is factory-only; it is not exported to customer repositories. No changes to the underlying human-operated initialization workflow are required.

## Start

- Windows: double-click `Start_Project_Wizard.cmd` from the factory root. It uses a compatible existing Python environment with PyYAML, or asks before creating `.venv` and installing PyYAML using the configured package index. Existing `.venv` directories are not modified automatically. Python 3.11 must be installed for automatic environment creation.
- macOS/Linux: run `./start_project_wizard.sh` from the factory root with Python 3.11–3.14 and PyYAML available. If permissions were lost during ZIP extraction, run `sh start_project_wizard.sh`.
- Alternative from the factory root: `python -m scripts.project_wizard`. `--no-browser` prints the URL without opening the browser; `--port 8765` selects a fixed local port.

The launcher opens the browser on a loopback-only HTTP service with a random available port. Keep the launcher running. Press Ctrl+C to stop. If the browser does not open automatically, copy the URL shown in the console. Opening `project-wizard.html` directly does not initialize anything: the local Python backend is necessary for filesystem access.

## Workflow

1. Select **Start with Global Discovery** (unknown technology), **Technology already selected**, or **Activate a reviewed Discovery**.
2. Enter the requested fields. Use an absolute local path for the new destination; the parent must already exist and the destination must not exist. No cloud accounts, passwords, tokens or secrets are needed. Network paths and linked/reparse-point paths are intentionally rejected. In direct mode, RC5 does not persist project type, client alias or description; use Discovery if these records matter.
3. Click **Review initialization plan**. The server calls the real RC8 dry-run function. Nothing is written.
4. Review the report and confirm. **Create project** repeats the dry run and verifies the plan confirmation, then calls the native initializer or activation function. A changed Discovery snapshot or invalid approval blocks activation. Only an authorized human can write the original review; the wizard cannot approve it.
5. The result screen shows the real destination, native JSON report, next steps and a first Claude Code prompt. Open the directory in VS Code and prepare its own virtual environment. Neither Git nor cloud resources are created; no runtime validation or gate approval is performed.

A failed write may leave a newly reserved incomplete destination, as in RC5. Inspect the folder before retrying; use a different new destination if appropriate. No automatic deletion or cleanup is performed.

## Scope and trust

The server binds exclusively to 127.0.0.1. It rejects foreign Host/Origin headers, requires an unpredictable per-session request token, restricts operations to fixed schemas, signs the preview using an ephemeral HMAC, and does not execute shell commands or expose arbitrary files. Only the HTML page and fixed API endpoints are served. There is no telemetry, persisted browser state, file upload, external dependency beyond the existing PyYAML, or credential handling. Do not expose it through a proxy, remote port forwarding, shared host or agent-controlled browser; this is a single-user local tool, not an authentication boundary or sandbox against hostile local processes. Run in a human session separate from Claude. Do not run while another process is editing the source or destination. Existing RC5 policy and export manifest are unchanged; the add-on is not a native Claude tool. No GitHub changes are made.

See `docs/agentic/project-inception-guide.md` for review details, and the RC8 practical guide for G0–G6, DEV and CI/CD.

## Validation performed

- 15 new local HTTP API tests passed: all four project types, all four direct profiles, all four reviewed profile activations, confirmation enforcement, stale review/request rejection, existing-directory protection, host/origin/token checks and restricted endpoints.
- 19 original RC5 inception regression tests passed.
- Chromium UI checks created neutral and Fabric workspaces, rejected an unreviewed activation and checked responsive layout; no JavaScript errors were observed. Direct browser navigation to localhost was blocked by the test environment. For these UI checks, an injected test transport forwarded requests to the actual local HTTP backend. The normal browser-to-localhost connection and Windows launcher remain to be tested on a user's machine.
- Linux/Python 3.13; no new Spark, Terraform, Claude Code or cloud runtime certification attempted. The add-on does not change processing assets, governance, or the native initializer.

## RC5: select CI/CD separately from the data platform

The new form records GitHub Actions, Azure Pipelines, existing customer CI/CD or pending (Discovery only) in `config/devops.yaml`. Also record Terraform/existing/pending infrastructure strategy and controlled/manual/existing delivery. Direct and activated projects receive only the selected workflow provider. If pending was selected in Discovery, a human updates the configuration before inception review and re-generates the review hash; activation reads the reviewed decision. No remote or pipeline is created on the service. See `docs/agentic/enterprise-cicd-guide.md`. If the Windows launcher prompt does not respond, use `py -3.11 -m venv .venv`, `.\.venv\Scripts\python.exe -m pip install "PyYAML>=6,<7"`, `.\.venv\Scripts\python.exe -m scripts.project_wizard` from factory root. Existing venv is not overwritten.

## RC7 knowledge continuity

All generated workspaces include the private project knowledge subsystem. No raw customer content is requested by the wizard. Activation transfers only the exact reviewed ledger if present, not the inbox or search index; the review hash becomes stale on changes. Use `/kb-ingest` from the generated project, not from the wizard.
