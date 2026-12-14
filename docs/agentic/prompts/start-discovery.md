RC9.1: User states the goal in natural language. Parent resolves scope via `scripts.instance start` and uses the scoped runner for project scripts in this prompt. For technology alternatives run `scripts.instance run scripts.inception options`; do not ask the user to run routine queries.

# Start discovery
If workspace is `discovery`, use `python -m scripts.context_plan --global-discovery` and draft the global inception records per `project-inception-guide.md`. No increment or technology assumed. Stop for human review. Otherwise follow the increment process below.

# Start discovery for one increment (G0)
Read CLAUDE.md, project-status, roadmap and the selected increment status/gates. Run `python -m scripts.context_plan --increment <INC-ID> --gate G0 --skill discovery-assessment`. Use authorized inputs in docs/discovery/inputs/ and shared foundation decisions. Delegate relevant analysis to existing agents; consolidate drafts into the selected workpack (sources.yaml, gaps.yaml, discovery-assessment.md, status.md). Separate facts, assumptions, gaps and synthetic examples. Run `python -m scripts.increment check --id <INC-ID> --gate G0`. Report blockers and stop for human review; no approvals or implementation.
