terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.0" }
  }
  backend "s3" {}
}
variable "region" { type = string }
variable "account_id" { type = string }
variable "project" {
  type = string
  default = "lake-demo"
  validation {
    condition = can(regex("^[a-z][a-z0-9-]{2,14}$",var.project))
    error_message = "Project must contain 3-15 lowercase letters/digits/hyphens."
  }
}
provider "aws" {
  region = var.region
  allowed_account_ids = [var.account_id]
  default_tags { tags = {Project=var.project,Environment="prod",ManagedBy="Terraform"} }
}
module "platform" {
  source = "../../modules/platform"
  project = var.project
  environment = "prod"
  region = var.region
  account_id = var.account_id
  repo_root = abspath("${path.root}/../../..")
}
output "buckets" { value = module.platform.buckets }
output "databases" { value = module.platform.databases }
output "workflow_name" { value = module.platform.workflow_name }
output "validator_name" { value = module.platform.validator_name }
