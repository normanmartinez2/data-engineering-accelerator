# AWS Glue — reference profile

In the factory all provider assets are under `profiles/aws-glue/assets/`; after explicit initialization they are materialized at the original project-relative paths below. The factory itself does not run AWS. For full original operational instructions in an AWS project see `docs/agentic/aws-delivery-guide.md` (v0.4 reference, use v0.5 initializer and profile selector).

# AWS Glue — implemented reference profile

The complete original AWS v0.3 pipeline remains the reference. This profile owns runtime/infrastructure assets at their established paths:

| Responsibility | Existing path |
|---|---|
| S3/IAM/KMS/catalog/Glue/Lambda Terraform | `infrastructure/` |
| Environment examples | `config/{dev,uat,prod}.yaml` |
| Runtime metadata and pipeline | `metadata/catalog/tables.yaml`, `pipelines/customers.yaml` |
| AWS Glue runtime | `src/glue/customers_job.py` |
| Auxiliary AWS validation | `src/lambdas/file_validator/handler.py` |
| Serialized Parquet snapshot I/O | `src/datalake/pipeline.py` |
| Local profile adapter | `scripts/platforms/aws_glue.py` |
| CI/release | `.github/workflows/{ci,deploy}.yml` |
| AWS-specific design/operations | `docs/architecture/{high-level-design,low-level-design}.md`, `docs/operations/` |

The pure transformation functions, SQL, profiling and workpack are shared. The profile owns the AWS deployment packaging; the ZIP still contains `customers_job.py`, `datalake.zip`, `file_validator.zip` as separate build artifacts under `dist/`. SQL bundle generation is shared; the AWS build embeds it in the Python ZIP.

```powershell
python -m scripts.profile validate --expect aws-glue
python -m scripts.profile skills --gate G4
python -m scripts.profile run validate-metadata
python -m scripts.profile run build
python -m scripts.profile run run-local
```

The legacy command names `scripts.validate_metadata`, `scripts.build_artifacts`, `scripts.run_local` are retained and reject non-AWS active profiles. The local adapter uses no AWS API and writes only the expected local demo/build outputs. `run-local` requires Python 3.11, Spark 3.5.4 and Java 17 in the supported baseline. CI enforces this runtime; actual AWS validation still requires authorized DEV and independent approvals. The reference is not a generic N-pipeline generator; the Terraform module reads the customer demo manifest. Snapshot publication is not atomic; do not assume ACID or incremental processing. PROD apply remains blocked.

## v1.0 RC parity lab
Run `python -m scripts.run_aws_reference --destination <new-local-directory>` with Spark/PyArrow for the common Customers/Orders contract and real Parquet validation. It does not change or deploy the original Customers Glue job and is not certified in AWS.
