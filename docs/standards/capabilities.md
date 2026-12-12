# Capability contract (initial, v0.5.2)

At G1/G2 identify needed capabilities from approved requirements. `docs/project/capabilities.yaml` starts empty; populate explicitly (not an approval). Example:

```yaml
schema_version: 1
capabilities:
  batch_ingestion: required
  transactional_tables: required
  streaming_ingestion: optional
  cdc: not_required
```

Run `python -m scripts.capabilities --requirements docs/project/capabilities.yaml` in a selected project, or inspect a factory candidate via `--profile azure-databricks`. `--require-reference` exits 2 for missing reference coverage. States: `reference` = actual reference assets exist, not cloud-certified; `starter` = source templates/local support; `planned` = proposed, not implemented; `not_supported` = no implementation in current release. Missing or unsupported requirements are recorded as G2 gaps and implementation stories. No automatic changes, deployments or gate approvals. Do not assume Spark, a storage format, identity or lineage are interchangeable. Capability choices remain human-approved through existing G2 artifacts; this advisory checker is not a new gate engine. All four profiles claim reference only for concrete supplied assets, not cloud certification. Future versions may expand mappings and support non-Spark engines.

## v0.7 extension
The catalogue now includes `incremental_batch`, `scd_type_1`, `scd_type_2`, `keyed_upsert`, `multi_pipeline`, `delta_merge` and `historical_join` (25 total). Use `scripts.pipeline_plan` to derive needs from an executable manifest, review the topological order and map required capabilities to the selected profile. `--target delta` adds transactional tables and MERGE. This is coverage of supplied **bounded local reference assets**, not automatic cloud generation or certified deployment. The local engine runs in all four profiles; starter status remains conservative for the Microsoft starters. Read `docs/agentic/capability-driven-engineering.md` for exact semantics and limitations.
