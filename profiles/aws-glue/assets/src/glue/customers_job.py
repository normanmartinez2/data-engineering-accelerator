"""Glue 5.0 Spark entrypoint; package provided via --extra-py-files."""
import sys
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from datalake.pipeline import run_stage


def main():
    args = getResolvedOptions(sys.argv, ["JOB_NAME", "stage", "source", "target", "quarantine"])
    context = GlueContext(SparkContext.getOrCreate())
    job = Job(context)
    job.init(args["JOB_NAME"], args)
    run_stage(context.spark_session, args["stage"], args["source"], args["target"], args["quarantine"])
    job.commit()


if __name__ == "__main__":
    main()
