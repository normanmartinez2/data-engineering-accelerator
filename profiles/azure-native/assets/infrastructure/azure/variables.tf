variable "subscription_id" { type = string }
variable "location" { type = string }
variable "project" {
  type = string
  validation {
    condition = can(regex("^[a-z][a-z0-9-]{2,10}[a-z0-9]$", var.project))
    error_message = "Use 4-12 lowercase alphanumeric/hyphen characters."
  }
}
variable "unique_suffix" {
  type = string
  validation {
    condition = can(regex("^[a-z0-9]{4}$", var.unique_suffix))
    error_message = "Supply four lowercase alphanumeric characters to make storage globally unique."
  }
}
variable "environment" {
  type = string
  validation {
    condition = contains(["dev", "uat"], var.environment)
    error_message = "Only DEV or UAT; no production reference."
  }
}
variable "operator_subnet_id" { type = string }
variable "private_dns_zone_ids" {
  type = map(string)
  validation {
    condition = toset(keys(var.private_dns_zone_ids)) == toset(["dfs", "blob", "dev"])
    error_message = "Provide approved dfs, blob and Synapse dev private DNS zones."
  }
}
variable "admin_group_name" { type = string }
variable "admin_group_object_id" { type = string }
variable "landing_operator_object_id" { type = string }
variable "qa_group_object_id" { type = string }
