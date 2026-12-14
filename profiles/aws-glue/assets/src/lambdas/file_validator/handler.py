"""On-demand validation of the expected synthetic CSV object metadata."""
import os
import boto3


def handler(event, context):
    bucket = os.environ["BRONZE_BUCKET"]
    key = event.get("key", "")
    if key != "raw/customers/customers.csv":
        return {"valid": False, "reason": "unsupported_key"}
    response = boto3.client("s3").head_object(Bucket=bucket, Key=key)
    valid = 0 < response["ContentLength"] <= int(os.environ.get("MAX_BYTES", "104857600"))
    return {"valid": valid, "reason": "ok" if valid else "invalid_size"}
