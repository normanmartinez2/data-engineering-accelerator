variable "prefix" { type = string }
variable "buckets" { type = map(string) }
variable "key_arn" { type = string }
variable "manifest" { type = any }
variable "artifact_dir" { type = string }
variable "region" { type = string }
locals {
  stages = var.manifest.stages
  files = toset(["customers_job.py","datalake.zip","file_validator.zip"])
  object_keys = {for f in local.files : f => "releases/${filesha256("${var.artifact_dir}/${f}")}/${f}"}
}
resource "aws_s3_object" "release" {
  for_each = local.files
  bucket = var.buckets.artifacts
  key = local.object_keys[each.key]
  source = "${var.artifact_dir}/${each.key}"
  source_hash = filesha256("${var.artifact_dir}/${each.key}")
  server_side_encryption = "aws:kms"
  kms_key_id = var.key_arn
}
resource "aws_iam_role" "job" {
  for_each = local.stages
  name = "${var.prefix}-${each.key}-glue"
  assume_role_policy = jsonencode({Version="2012-10-17",Statement=[{Effect="Allow",Principal={Service="glue.amazonaws.com"},Action="sts:AssumeRole"}]})
}
resource "aws_iam_role_policy" "job" {
  for_each = local.stages
  role = aws_iam_role.job[each.key].id
  policy = jsonencode({Version="2012-10-17",Statement=concat([
    {Effect="Allow",Action=["s3:GetBucketLocation","s3:ListBucket"],Resource=distinct([for b in [var.buckets[each.value.source_layer],var.buckets[each.value.target_layer],var.buckets.artifacts,var.buckets.quarantine]:"arn:aws:s3:::${b}"])},
    {Effect="Allow",Action=["s3:GetObject"],Resource=["arn:aws:s3:::${var.buckets[each.value.source_layer]}/${each.value.source_prefix}${endswith(each.value.source_prefix,"/")?"*":""}","arn:aws:s3:::${var.buckets.artifacts}/releases/*"]},
    {Effect="Allow",Action=["s3:GetObject","s3:PutObject","s3:DeleteObject","s3:AbortMultipartUpload"],Resource=["arn:aws:s3:::${var.buckets[each.value.target_layer]}/${each.value.target_prefix}*","arn:aws:s3:::${var.buckets.artifacts}/temp/${each.key}/*"]},
    {Effect="Allow",Action=["kms:Decrypt","kms:Encrypt","kms:GenerateDataKey","kms:DescribeKey"],Resource=var.key_arn},
    {Effect="Allow",Action=["logs:CreateLogGroup","logs:CreateLogStream","logs:PutLogEvents"],Resource="arn:aws:logs:${var.region}:*:log-group:/aws-glue/*"},
    {Effect="Allow",Action=["cloudwatch:PutMetricData"],Resource="*",Condition={StringEquals={"cloudwatch:namespace"="Glue"}}}
  ], each.key=="silver" ? [{Effect="Allow",Action=["s3:GetObject","s3:PutObject","s3:DeleteObject","s3:AbortMultipartUpload"],Resource=["arn:aws:s3:::${var.buckets.quarantine}/${var.manifest.quarantine_prefix}*"]}] : [])})
}
resource "aws_glue_job" "stage" {
  for_each = local.stages
  name = "${var.prefix}-${each.key}-customers"
  role_arn = aws_iam_role.job[each.key].arn
  glue_version = "5.0"
  worker_type = "G.1X"
  number_of_workers = 2
  timeout = 20
  max_retries = 0
  execution_property { max_concurrent_runs = 1 }
  command {
    name = "glueetl"
    script_location = "s3://${var.buckets.artifacts}/${aws_s3_object.release["customers_job.py"].key}"
    python_version = "3"
  }
  default_arguments = {
    "--stage" = each.key
    "--source" = "s3://${var.buckets[each.value.source_layer]}/${each.value.source_prefix}"
    "--target" = "s3://${var.buckets[each.value.target_layer]}/${each.value.target_prefix}"
    "--quarantine" = "s3://${var.buckets.quarantine}/${var.manifest.quarantine_prefix}"
    "--extra-py-files" = "s3://${var.buckets.artifacts}/${aws_s3_object.release["datalake.zip"].key}"
    "--TempDir" = "s3://${var.buckets.artifacts}/temp/${each.key}/"
    "--job-bookmark-option" = "job-bookmark-disable"
    "--enable-metrics" = "true"
    "--enable-observability-metrics" = "true"
  }
  depends_on = [aws_iam_role_policy.job]
}
resource "aws_glue_workflow" "customers" {
  name = "${var.prefix}-customers"
  max_concurrent_runs = 1
}
resource "aws_glue_trigger" "start" {
  name = "${var.prefix}-start-customers"
  type = "ON_DEMAND"
  workflow_name = aws_glue_workflow.customers.name
  actions { job_name = aws_glue_job.stage["bronze"].name }
}
resource "aws_glue_trigger" "next" {
  for_each = {for k,v in local.stages : k => v if length(v.depends_on)>0}
  name = "${var.prefix}-${each.key}-trigger"
  type = "CONDITIONAL"
  workflow_name = aws_glue_workflow.customers.name
  start_on_creation = true
  actions { job_name = aws_glue_job.stage[each.key].name }
  predicate {
    logical = "AND"
    dynamic "conditions" {
      for_each = each.value.depends_on
      content {
        job_name = aws_glue_job.stage[conditions.value].name
        state = "SUCCEEDED"
      }
    }
  }
}
resource "aws_iam_role" "lambda" {
  name = "${var.prefix}-file-validator"
  assume_role_policy = jsonencode({Version="2012-10-17",Statement=[{Effect="Allow",Principal={Service="lambda.amazonaws.com"},Action="sts:AssumeRole"}]})
}
resource "aws_cloudwatch_log_group" "lambda" {
  name = "/aws/lambda/${var.prefix}-file-validator"
  retention_in_days = 30
}
resource "aws_iam_role_policy" "lambda" {
  role = aws_iam_role.lambda.id
  policy = jsonencode({Version="2012-10-17",Statement=[
    {Effect="Allow",Action="s3:GetObject",Resource="arn:aws:s3:::${var.buckets.bronze}/raw/customers/customers.csv"},
    {Effect="Allow",Action=["logs:CreateLogStream","logs:PutLogEvents"],Resource="${aws_cloudwatch_log_group.lambda.arn}:*"}
  ]})
}
resource "aws_lambda_function" "validator" {
  function_name = "${var.prefix}-file-validator"
  role = aws_iam_role.lambda.arn
  runtime = "python3.11"
  handler = "handler.handler"
  s3_bucket = var.buckets.artifacts
  s3_key = aws_s3_object.release["file_validator.zip"].key
  source_code_hash = filebase64sha256("${var.artifact_dir}/file_validator.zip")
  timeout = 10
  environment { variables = {BRONZE_BUCKET=var.buckets.bronze,MAX_BYTES="104857600"} }
  depends_on = [aws_iam_role_policy.lambda]
}
output "workflow_name" { value = aws_glue_workflow.customers.name }
output "validator_name" { value = aws_lambda_function.validator.function_name }
