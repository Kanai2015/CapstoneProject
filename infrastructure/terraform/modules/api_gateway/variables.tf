# API Gateway Module - Variables

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "upload_lambda_arn" {
  description = "ARN of the Upload Lambda function"
  type        = string
}

variable "upload_lambda_name" {
  description = "Name of the Upload Lambda function"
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
