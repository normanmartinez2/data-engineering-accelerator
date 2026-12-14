# High-level design
```mermaid
flowchart TD
  A[Customer CSV] --> B[S3 Bronze raw]
  B --> C[Glue Bronze job]
  C --> D[S3 Bronze staged]
  D --> E[Glue Silver job]
  E --> F[S3 Silver]
  E --> Q[S3 Quarantine]
  F --> G[Glue Gold job]
  G --> H[S3 Gold]
  W[Glue Workflow] -. orchestration .-> C
  W -. orchestration .-> E
  W -. orchestration .-> G
  D -. metadata .-> K[Glue Catalog]
  F -. metadata .-> K
  H -. metadata .-> K
  L[Lambda validator] -. optional preflight .-> B
```
Each environment uses independent buckets and Terraform state; separate AWS accounts recommended. IAM and KMS protect resources; CloudWatch captures runtime logs. Athena can query the catalog after approved consumer access and result-bucket setup. Lake Formation, ingestion connectors, scheduling, dashboards and alerting remain extensions, not provisioned in this MVP.
