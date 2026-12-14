# ADR 011 — Azure Databricks reference (v0.6.0)

**Status:** Reference design decision; not a customer G2 approval or production certification.

## Decision
Introduce the second reference profile using managed Delta tables in a dedicated DEV/UAT UC catalog, separate AzureRM and Unity Catalog Terraform roots, Lakeflow Jobs and a deterministic Python wheel. Keep the existing regional metastore assignment, approved compute, network integration, and workspace identities as prerequisites. Bundle owns the job; Terraform owns platform/catalog; job owns tables. Use an isolated synthetic full snapshot and independent row-level oracle. No group-atomic commit, streaming, CDC, incremental MERGE, SCD2, Lakeflow declarative pipelines or PROD in this release.

## Consequences
Both AWS and Databricks have concrete reference assets; Azure Native and Fabric remain starters. Local Spark/Delta and vendor runtime must be validated independently. Actual AWS/Databricks functional parity is not demonstrated until both execute. Official Databricks skills require human review at a pinned commit, license and notices, exact hash lock and selected-only import. No plugin hooks, MCP, cloud credentials or implicit install. Claude Code is the only supported engineering assistant; business code remains portable.
