# Databricks notebook source
# MAGIC %md
# MAGIC # RC3 — Customers Bronze: one DEV story
# MAGIC Synthetic reference only. Install the reviewed project wheel on the task compute.
# MAGIC Use an authorized, dedicated `dea_<project>_dev` catalog and frozen synthetic CSV.
# MAGIC Define parameters in the notebook job before execution. Never use a production identity.

# COMMAND ----------

from platform_runtime.dev_bronze_story import run

# COMMAND ----------

dbutils.widgets.text('catalog', '')
dbutils.widgets.text('batch_id', '')
dbutils.widgets.text('ingested_at', '')
dbutils.widgets.text('confirm_synthetic', 'no')

# COMMAND ----------

result = run(spark, dbutils.widgets.get('catalog'), dbutils.widgets.get('batch_id'),
             dbutils.widgets.get('ingested_at'), dbutils.widgets.get('confirm_synthetic'))
print(result)  # Metrics only. Independent QA still reads the actual Delta table.
