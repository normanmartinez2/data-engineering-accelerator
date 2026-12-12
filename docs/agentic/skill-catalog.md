# Skill catalog

Canonical instructions under `.claude/skills/`; Claude Code adapters delegate to them.

| Skill | Role | Stage | Output |
|---|---|---|---|
| `discovery-assessment` | business-analyst | G0 | sources.yaml, gaps.yaml; discovery-assessment.md |
| `requirements-engineering` | business-analyst | G1 | requirements.yaml; requirements-summary.md |
| `extract-business-rules` | business-analyst | G1 | rules.yaml |
| `analyze-source-system` | data-engineer | G2 | datasets.yaml (source entries); source-inventory.md |
| `create-source-target-mapping` | data-engineer | G2 | mappings.yaml; update datasets.yaml |
| `architecture-review` | data-architect | G2 | architecture-review.md; gaps.yaml updates; proposed ADRs |
| `create-adr` | data-architect | G2 | adr/ADR-NNN-title.md |
| `generate-backlog` | delivery-planner | G3 | stories.yaml; backlog.md |
| `analyze-dependencies` | delivery-planner | G3 | dependencies.md; updates to stories.yaml |
| `create-implementation-plan` | delivery-planner | G3 | implementation-plan.md; status.md; stories.yaml readiness updates |
| `generate-test-cases` | qa-engineer | G2/G3 | test-cases.yaml |
| `validate-traceability` | qa-engineer | G1–G5 | traceability-report.md |
| `review-definition-of-done` | qa-engineer | G4/G5 | definition-of-done-review.md; evidence.yaml updates |
| `create-data-pipeline` | data-engineer | G4 | See canonical procedure |
| `create-terraform-module` | cloud-infrastructure | G4 | See canonical procedure |
| `create-data-contract` | data-architect | G2 | See canonical procedure |
| `review-security` | security-reviewer | G2/G5 | See canonical procedure |
| `review-data-quality` | qa-engineer | G4/G5 | See canonical procedure |

## v0.3 — Advanced Data Engineering

| Skill | Role | Stage | Output |
|---|---|---|---|
| `create-use-case` | business-analyst | G1/G2 | use-cases.yaml and scope links |
| `data-profiling` | data-engineer | G2 (optional G0) | local aggregate profile and gaps |
| `create-exploration-notebook` | data-engineer | G2/G4/G5 optional | reusable local notebook |
| `create-pyspark-transformation` | data-engineer | G4 | reusable PySpark functions, tests |
| `create-sql-transformation` | data-engineer | G4 | reviewed SQL, bundle and tests |
| `validate-transformation` | qa-engineer | G4/G5 | independent tests, reconciliation and evidence |
| `optimize-spark-job` | data-engineer | G4/G5 optional | measured or explicitly unmeasured assessment |

## v0.5 — profile-specific skills
25 common skills are installed in every project. Only selected-profile skills are added from the pack. In the factory none of the provider skills are active. Use `python -m scripts.profile skills --gate G4` and read the selected profile README for the full list and evidence requirements. Each own skill has one native Claude definition. Databricks external skills are optional imports under the selected profile, with a human-reviewed hash lock.
