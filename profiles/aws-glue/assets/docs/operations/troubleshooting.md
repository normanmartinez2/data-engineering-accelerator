# Troubleshooting
- Local Spark: verify Python 3.11 and Java 17, set JAVA_HOME and SPARK_LOCAL_IP=127.0.0.1 if required; use Linux/WSL or official Glue Docker if Windows Hadoop issues arise.
- Terraform: build dist first; check account and region, provider installation and backend permissions. `terraform init -backend=false` for local validation only.
- Glue: verify job role KMS and object permissions; trigger workflow not isolated job. Inspect stage errors before replay.
