# Storage Module - Outputs

output "uploads_bucket_name" {
  description = "Name of the uploads S3 bucket"
  value       = aws_s3_bucket.uploads.id
}

output "uploads_bucket_arn" {
  description = "ARN of the uploads S3 bucket"
  value       = aws_s3_bucket.uploads.arn
}

output "outputs_bucket_name" {
  description = "Name of the outputs S3 bucket"
  value       = aws_s3_bucket.outputs.id
}

output "outputs_bucket_arn" {
  description = "ARN of the outputs S3 bucket"
  value       = aws_s3_bucket.outputs.arn
}

output "metadata_table_name" {
  description = "Name of the DynamoDB metadata table"
  value       = aws_dynamodb_table.metadata.name
}

output "metadata_table_arn" {
  description = "ARN of the DynamoDB metadata table"
  value       = aws_dynamodb_table.metadata.arn
}
