# Technology packs — v0.9

The neutral factory has no cloud selected. `scripts.init_project` exports one independent project with explicit cloud/platform and an empty workpack. `core.yaml` lists common skills, roles and shared paths. `export-manifest.json` is the explicit file inventory used by the initializer. Profile `assets/` are inactive templates, not separate versioned repositories. Shared Azure runtime templates are in `shared/azure-spark/assets/` and only exported to Azure projects. AWS original reference artifacts are retained separately in its pack (not exported, regenerated through build).

| Profile | Status | Local actions |
|---|---|---|
| aws-glue | reference | validate-metadata, build, run-local |
| azure-native | reference | validate-metadata, build, run-local |
| azure-fabric | reference | validate-metadata, build, run-local |
| azure-databricks | reference | validate-metadata, build, run-local |

`reference` = code/infra exists; actual runtime/cloud validation outstanding. `starter` = initialized engineering project with draft plans, explicit runtime source, common local validation and packaging; no cloud deployment implementation. No default, no fallback, no automated approvals. See `docs/agentic/technology-profile-guide.md`.
