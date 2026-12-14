# Progressive context loading (v0.5.2)

Applies to Claude Code. RC4 neutral workspace: `python -m scripts.context_plan --global-discovery` returns common discovery/assessment skills and paths, with no increment or provider context. Read the actual inception catalog and authorized sources, not synthetic examples. After activation use the increment procedure below. The root instructions are the bootstrap, not a request to read the entire repository. The active project profile, actual gate, approved task and scoped file instructions determine the next context.

| Level | Load | When |
|---|---|---|
| 0 | CLAUDE.md and relevant scoped instructions, config/project-profile.yaml | Session start |
| 1 | docs/project/increments/<INC-ID>/status.md and gates.yaml; applicable workflow | Before any customer work |
| 2 | Role and selected canonical SKILL.md, specific workpack records and references for assigned story | Task selection |
| 3 | Selected profile README and relevant provider patterns | Design or provider integration only |
| 4 | Skill references/examples/templates, catalog schema, approved ADRs, End-to-End guide section | As needed |

Use `python -m scripts.context_plan --increment <INC-ID> --gate G2` for a read-only list of candidates and paths. Add `--role data-engineer --skill data-profiling` only if candidates permit. At G4, use `--story US-001` (replace with actual assigned ID) and repeat `--skill` for each selected skill. A context plan contains IDs/status and paths, not source content, and does not prove a gate approved or grant authorization. Resolve full dependencies of the selected records (UC, FR/NFR, BR, DS, MAP, PL, TC); read their specific content from the workpack. At discovery read only authorized source files and record precise locators. Do not ignore a relevant constraint to save context. Independent QA must read acceptance criteria, not merely implementation output.

Canonical entrypoint: `docs/agentic/end-to-end-delivery-guide.md`. Read the relevant section only. Historical docs, previous validation reports, baseline artifacts and other profile packs are explicitly outside ordinary agent context. Do not glob recursively over `docs/agentic/` or `.claude/skills/`. Archived procedures preserved in `references/full-procedure.md` are consulted for edge cases or when a required detail is absent; the short skill entrypoint and current guardrails are authoritative. History is evidence, not live instructions. Keep existing human approvals intact and stop on contradictions. Export excludes factory history. Never expose private inputs to external tools without approval.

Record current stage, selected IDs, changed paths, actual checks, blockers and next human decision in `docs/project/increments/<INC-ID>/status.md` when handing off. This replaces reliance on a chat transcript. The planner is advisory and does not enforce assistant context-window behavior; measure actual runtime token use separately.

RC6: use `scripts.project_kb context` on demand with the actual gate, increment and search terms. Confirmed knowledge is supporting evidence, candidates and disputes remain open. No raw-source bulk loading; the context planner emits only the retrieval command. See `docs/agentic/project-knowledge-guide.md`.
