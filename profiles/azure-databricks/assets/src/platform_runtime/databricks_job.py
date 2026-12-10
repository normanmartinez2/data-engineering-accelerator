"""Approved Azure Databricks Spark entrypoint template; never runs on import."""
from platform_runtime.snapshot import main

if __name__ == "__main__":
    raise SystemExit(main('azure-databricks'))
