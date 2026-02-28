# Lambda Module - Variables

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "uploads_bucket_name" {
  description = "Name of the uploads S3 bucket"
  type        = string
}

variable "outputs_bucket_name" {
  description = "Name of the outputs S3 bucket"
  type        = string
}

variable "metadata_table_name" {
  description = "Name of the DynamoDB metadata table"
  type        = string
}

variable "upload_lambda_role_arn" {
  description = "ARN of the Upload Lambda IAM role"
  type        = string
}

variable "processing_lambda_role_arn" {
  description = "ARN of the Processing Lambda IAM role"
  type        = string
}

variable "uploads_bucket_arn" {
  description = "ARN of the uploads S3 bucket"
  type        = string
}
