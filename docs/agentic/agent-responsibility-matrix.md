# Agent responsibility matrix
| Role | Accountable for drafting | Independent review / boundary |
|---|---|---|
| Coordinator | stage execution, merge results, report status | No gate approval |
| Business Analyst | discovery, requirements, rules | Business owner approves |
| Data Architect | design, contracts, ADRs | Architect human approves |
| Data Engineer | mappings, common transformations, active-profile runtime code and pipelines | No identity/permission changes |
| Cloud Infrastructure (`cloud-infrastructure`) | platform/IaC and access dependencies | No apply/destroy |
| Delivery Planner | backlog, dependencies, plan | Delivery lead approves |
| QA Engineer | test specs and actual evidence | Does not fabricate results |
| Security Reviewer | independent security findings | Read-only |
| DevOps Engineer | CI/CD, packaging and release readiness | No deployment/push |

The coordinator assigns disjoint write paths and requests reviewer findings. Agent instructions are behavioral controls, not hard security boundaries. All decisions belong to authorized humans.

## v0.3 responsibilities
Business Analyst owns `create-use-case` with Architect, QA and Planner review. Data Engineer owns `data-profiling`, `create-exploration-notebook`, `create-pyspark-transformation`, `create-sql-transformation`, `optimize-spark-job`; QA independently owns `validate-transformation`. Architect reviews contracts/UC links and optimization affecting design; Infrastructure reviews resource sizing; Security reviews data handling; DevOps verifies SQL bundle, zip and strict CI; Delivery Planner traces UC to ready stories. No role approves on behalf of humans.

## v0.5
Eight roles remain; the legacy infrastructure role ID becomes `cloud-infrastructure`. Architect owns the technology profile decision proposal at G2; authorized humans approve it. Map old workpack role references to this canonical role during delegation, preserving approvals and evidence. Data Engineer chooses the runtime integration skill from the active profile; QA and DevOps independently check routing and actual runtime evidence. See `technology-profile-guide.md`.
