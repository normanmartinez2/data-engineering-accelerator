terraform {
  required_version = ">= 1.10.5, < 2.0"
  required_providers {
    databricks = {
      source = "databricks/databricks"
      version = "~> 1.65"
    }
  }
}
provider "databricks" { host = var.workspace_host }
resource "databricks_storage_credential" "reference" {
  name = "${var.catalog_name}_mi"
  azure_managed_identity { access_connector_id = var.access_connector_id }
  comment = "Dedicated reference access connector"
}
resource "databricks_external_location" "managed" {
  name = "${var.catalog_name}_managed"
  url = var.managed_url
  credential_name = databricks_storage_credential.reference.name
}
resource "databricks_external_location" "landing" {
  name = "${var.catalog_name}_landing"
  url = var.landing_url
  credential_name = databricks_storage_credential.reference.name
}
resource "databricks_catalog" "reference" {
  name = var.catalog_name
  storage_root = "${trimsuffix(var.managed_url, "/")}/catalog"
  comment = "Dedicated non-production synthetic reference"
  depends_on = [databricks_external_location.managed]
  lifecycle {
    prevent_destroy = true
    precondition {
      condition = var.runtime_application_id != var.qa_principal && var.managed_url != var.landing_url
      error_message = "Use distinct runtime and QA identities and separate storage containers."
    }
  }
}
resource "databricks_schema" "layer" {
  for_each = toset(["landing", "bronze", "silver", "quarantine", "gold"])
  catalog_name = databricks_catalog.reference.name
  name = each.key
  lifecycle { prevent_destroy = true }
}
resource "databricks_volume" "input" {
  name = "input"
  catalog_name = databricks_catalog.reference.name
  schema_name = databricks_schema.layer["landing"].name
  volume_type = "EXTERNAL"
  storage_location = "${trimsuffix(var.landing_url, "/")}/input"
  depends_on = [databricks_external_location.landing]
  lifecycle { prevent_destroy = true }
}
resource "databricks_grant" "runtime_catalog" {
  catalog = databricks_catalog.reference.name
  principal = var.runtime_application_id
  privileges = ["USE_CATALOG"]
}
resource "databricks_grant" "runtime_schema" {
  for_each = databricks_schema.layer
  schema = each.value.id
  principal = var.runtime_application_id
  privileges = each.key == "landing" ? ["USE_SCHEMA"] : ["USE_SCHEMA", "CREATE_TABLE", "SELECT", "MODIFY"]
}
resource "databricks_grant" "runtime_volume" {
  volume = databricks_volume.input.id
  principal = var.runtime_application_id
  privileges = ["READ_VOLUME"]
}
resource "databricks_grant" "qa_catalog" {
  catalog = databricks_catalog.reference.name
  principal = var.qa_principal
  privileges = ["USE_CATALOG"]
}
resource "databricks_grant" "qa_schema" {
  for_each = { for k, v in databricks_schema.layer : k => v if k != "landing" }
  schema = each.value.id
  principal = var.qa_principal
  privileges = ["USE_SCHEMA", "SELECT"]
}
output "catalog_name" { value = databricks_catalog.reference.name }
output "landing_volume" { value = "/Volumes/${var.catalog_name}/landing/input" }
