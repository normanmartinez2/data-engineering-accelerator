# Notebook practices

Install `.[test,spark,notebook]`; select `.venv` kernel in VS Code. `notebooks/templates/exploration.ipynb` and `notebooks/examples/uc001_customer_analytics.ipynb` are synthetic patterns, not client artifacts. `python -m scripts.build_notebooks --output <new-path>` refuses overwrite. `python -m scripts.execute_notebook --output logs/uc001-executed.ipynb` executes only the bundled example. The local kernel must have the editable package and Java 17 available. For an authorized Glue Interactive Session, configure official Glue kernels, region, account, role, network and session budget outside this accelerator; no automatic provisioning/session start. Clear outputs before versioning.

The local notebook template is shared. In an Azure/Fabric/Databricks starter, choose an approved kernel or runtime, enforce workspace permissions and cost controls, and independently test imports. Starter cloud deployment is not implemented; validate the real runtime independently.
