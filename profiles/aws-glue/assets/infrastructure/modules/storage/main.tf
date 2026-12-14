variable "prefix" { type = string }
variable "account_id" { type = string }
locals { layers = toset(["bronze", "silver", "gold", "quarantine", "artifacts"]) }
resource "aws_kms_key" "lake" {
  description         = "${var.prefix} data lake"
  enable_key_rotation = true
}
resource "aws_kms_alias" "lake" {
  name          = "alias/${var.prefix}-lake"
  target_key_id = aws_kms_key.lake.key_id
}
resource "aws_s3_bucket" "lake" {
  for_each = local.layers
  bucket   = "${var.prefix}-${var.account_id}-${each.key}"
  force_destroy = false
}
resource "aws_s3_bucket_public_access_block" "lake" {
  for_each = aws_s3_bucket.lake
  bucket = each.value.id
  block_public_acls = true
  block_public_policy = true
  ignore_public_acls = true
  restrict_public_buckets = true
}
resource "aws_s3_bucket_versioning" "lake" {
  for_each = aws_s3_bucket.lake
  bucket = each.value.id
  versioning_configuration { status = "Enabled" }
}
resource "aws_s3_bucket_ownership_controls" "lake" {
  for_each = aws_s3_bucket.lake
  bucket = each.value.id
  rule { object_ownership = "BucketOwnerEnforced" }
}
resource "aws_s3_bucket_server_side_encryption_configuration" "lake" {
  for_each = aws_s3_bucket.lake
  bucket = each.value.id
  rule {
    bucket_key_enabled = true
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
      kms_master_key_id = aws_kms_key.lake.arn
    }
  }
}
resource "aws_s3_bucket_policy" "tls" {
  for_each = aws_s3_bucket.lake
  bucket = each.value.id
  policy = jsonencode({Version="2012-10-17",Statement=[{Sid="RequireTLS",Effect="Deny",Principal="*",Action="s3:*",Resource=[each.value.arn,"${each.value.arn}/*"],Condition={Bool={"aws:SecureTransport"="false"}}}]})
  depends_on = [aws_s3_bucket_public_access_block.lake]
}
output "buckets" { value = { for k,v in aws_s3_bucket.lake : k => v.id } }
output "key_arn" { value = aws_kms_key.lake.arn }
