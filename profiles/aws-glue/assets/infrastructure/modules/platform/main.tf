variable "project" { type = string }
variable "environment" { type = string }
variable "region" { type = string }
variable "account_id" { type = string }
variable "repo_root" { type = string }
locals { prefix = "${var.project}-${var.environment}" }
module "storage" {
  source = "../storage"
  prefix = local.prefix
  account_id = var.account_id
}
module "catalog" {
  source = "../catalog"
  prefix = local.prefix
  buckets = module.storage.buckets
  tables = yamldecode(file("${var.repo_root}/metadata/catalog/tables.yaml"))
  depends_on = [module.storage]
}
module "processing" {
  source = "../processing"
  prefix = local.prefix
  buckets = module.storage.buckets
  key_arn = module.storage.key_arn
  manifest = yamldecode(file("${var.repo_root}/pipelines/customers.yaml"))
  artifact_dir = "${var.repo_root}/dist"
  region = var.region
  depends_on = [module.storage,module.catalog]
}
output "buckets" { value = module.storage.buckets }
output "databases" { value = module.catalog.databases }
output "workflow_name" { value = module.processing.workflow_name }
output "validator_name" { value = module.processing.validator_name }
