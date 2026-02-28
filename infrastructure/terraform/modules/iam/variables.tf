# IAM Module - Variables

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "uploads_bucket_arn" {
  description = "ARN of the uploads S3 bucket"
  type        = string
}

variable "outputs_bucket_arn" {
  description = "ARN of the outputs S3 bucket"
  type        = string
}

variable "metadata_table_arn" {
  description = "ARN of the DynamoDB metadata table"
  type        = string
}

variable "aws_region" {
  description = "AWS region"
  type        = string
}

variable "account_id" {
  description = "AWS account ID"
  type        = string
}
