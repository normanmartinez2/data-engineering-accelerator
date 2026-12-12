# Azure Native (ADF + Synapse Spark) — reference implementation v0.9.0

Reference code and Terraform for dedicated synthetic DEV/UAT, **not cloud-certified**. ADLS Gen2, Spark 3.5/Delta 3.2, three notebooks, ADF SynapseNotebook orchestration, managed identity, private endpoints, independent Delta readback and offline REST request generation. No cloud provisioned or API calls executed. The shared incremental/SCD engine is local SQLite; cloud-native MERGE, CDC, streaming, Purview, SQL catalog and production deployment are not implemented.

Read [the Azure Native Reference Guide](../../docs/agentic/azure-native-reference-guide.md) in the generated project (in factory: `assets/docs/agentic/azure-native-reference-guide.md`). It includes prerequisites, actual Terraform binding, CI/validation, release and G0–G6. Never use invented Azure IDs or approve/execute a cloud change from Claude.

```powershell
python -m scripts.profile validate
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
$env:REQUIRE_SPARK='1'
$env:REQUIRE_DELTA='1'
python -m pytest -ra
python -m scripts.run_synapse_local --destination C:\dev\native-delta-lab
```

The local lab requires Python 3.11, Java 17, PySpark and Delta JARs. `reference` denotes concrete assets, not an observed cloud run. See `VALIDATION.md`. Official references are linked in the guide.
