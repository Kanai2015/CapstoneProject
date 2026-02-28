# PDF Splitter Service - Outputs

output "uploads_bucket_name" {
  description = "Name of the S3 bucket for uploaded PDFs"
  value       = module.storage.uploads_bucket_name
}

output "outputs_bucket_name" {
  description = "Name of the S3 bucket for output PDFs"
  value       = module.storage.outputs_bucket_name
}

output "metadata_table_name" {
  description = "Name of the DynamoDB table for metadata"
  value       = module.storage.metadata_table_name
}

output "upload_lambda_arn" {
  description = "ARN of the Upload Lambda function"
  value       = module.lambda.upload_lambda_arn
}

output "processing_lambda_arn" {
  description = "ARN of the Processing Lambda function"
  value       = module.lambda.processing_lambda_arn
}

output "api_endpoint" {
  description = "API Gateway endpoint URL"
  value       = module.api_gateway.api_endpoint
}

output "upload_endpoint" {
  description = "Upload endpoint URL"
  value       = "${module.api_gateway.api_endpoint}/upload"
}

output "metadata_endpoint" {
  description = "Metadata endpoint URL"
  value       = "${module.api_gateway.api_endpoint}/metadata"
}

output "api_id" {
  description = "API Gateway REST API ID"
  value       = module.api_gateway.api_id
}

# Dashboard Outputs
output "dashboard_bucket_name" {
  description = "Name of the S3 bucket hosting the dashboard"
  value       = module.dashboard.bucket_name
}

output "dashboard_url" {
  description = "Dashboard URL (CloudFront or custom domain)"
  value       = module.dashboard.dashboard_url
}

output "cloudfront_distribution_id" {
  description = "CloudFront distribution ID for cache invalidation"
  value       = module.dashboard.cloudfront_distribution_id
}

output "cloudfront_domain_name" {
  description = "CloudFront distribution domain name"
  value       = module.dashboard.cloudfront_domain_name
}
