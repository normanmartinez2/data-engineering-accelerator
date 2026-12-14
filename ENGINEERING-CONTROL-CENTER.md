# Engineering Control Center — RC9

**Optional read-only interface.** RC9: select the outer instance path or its bound internal project. It does not initialize or activate RC9; use the Bootstrap guide. For the recommended Claude Desktop workflow use [DEA Project Bootstrap](docs/agentic/project-bootstrap-guide.md). No wizard required.

The RC5.1 add-on supplied in the baseline is integrated directly into RC8. No add-on extraction is necessary.

Start `Start_Control_Center.cmd` (Windows) or `bash start_control_center.sh` (macOS/Linux). Select a generated workspace to inspect profile, provider, infrastructure/delivery strategy and increments. The dashboard is read-only and links to the RC9 interactive guide with project-specific commands. Claude Desktop Code `/dea-init` is the primary neutral initialization path; Project Wizard is an optional browser UI for initialization or legacy separate-destination human activation. No command execution from the guide; the KB is operated from Claude Code or the project terminal. It does not expose private KB content through the dashboard.

The local server binds to loopback and checks Host, Origin and per-session authorization for writes. This is not a shared enterprise web service. See `PROJECT-WIZARD.md` and `docs/agentic/project-knowledge-guide.md`.
