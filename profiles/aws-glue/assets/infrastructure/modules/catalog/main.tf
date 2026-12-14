variable "prefix" { type = string }
variable "buckets" { type = map(string) }
variable "tables" {
  type = map(object({layer=string,name=string,prefix=string,columns=list(object({name=string,type=string}))}))
}
resource "aws_glue_catalog_database" "layer" {
  for_each = toset(["bronze", "silver", "gold"])
  name = "${replace(var.prefix,"-","_")}_${each.key}"
}
resource "aws_glue_catalog_table" "dataset" {
  for_each = var.tables
  database_name = aws_glue_catalog_database.layer[each.value.layer].name
  name = each.value.name
  table_type = "EXTERNAL_TABLE"
  parameters = { EXTERNAL = "TRUE", classification = "parquet" }
  storage_descriptor {
    location = "s3://${var.buckets[each.value.layer]}/${each.value.prefix}"
    input_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetInputFormat"
    output_format = "org.apache.hadoop.hive.ql.io.parquet.MapredParquetOutputFormat"
    ser_de_info { serialization_library = "org.apache.hadoop.hive.ql.io.parquet.serde.ParquetHiveSerDe" }
    dynamic "columns" {
      for_each = each.value.columns
      content {
        name = columns.value.name
        type = columns.value.type
      }
    }
  }
}
output "databases" { value = {for k,v in aws_glue_catalog_database.layer : k => v.name} }
