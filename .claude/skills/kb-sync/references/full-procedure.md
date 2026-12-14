# kb-sync procedure

Show `python -m scripts.project_kb change --id <CHG-ID>` and verify it is approved. Human runs `python -m scripts.project_kb sync --id <CHG-ID>` outside Claude, reviews diff, revisits affected gates and records `acknowledge`. Never run those commands from Claude or alter approvals.

Read `docs/agentic/project-knowledge-guide.md` for exact schemas, examples and limitations. Use `config/knowledge.yaml`.
