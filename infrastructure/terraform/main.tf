# PDF Splitter Service - Main Terraform Configuration

terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    archive = {
      source  = "hashicorp/archive"
      version = "~> 2.4"
    }
  }

  # Uncomment to use S3 backend for state management
  # backend "s3" {
  #   bucket         = "your-terraform-state-bucket"
  #   key            = "pdf-splitter-service/terraform.tfstate"
  #   region         = "us-east-1"
  #   encrypt        = true
  #   dynamodb_table = "terraform-state-lock"
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

# Data source for current AWS account
data "aws_caller_identity" "current" {}

# Data source for current AWS region
data "aws_region" "current" {}

# Storage Module - S3 Buckets and DynamoDB
module "storage" {
  source = "./modules/storage"

  project_name = var.project_name
  environment  = var.environment
  aws_region   = var.aws_region
  account_id   = data.aws_caller_identity.current.account_id
}

# IAM Module - Roles and Policies
module "iam" {
  source = "./modules/iam"

  project_name       = var.project_name
  environment        = var.environment
  uploads_bucket_arn = module.storage.uploads_bucket_arn
  outputs_bucket_arn = module.storage.outputs_bucket_arn
  metadata_table_arn = module.storage.metadata_table_arn
  aws_region         = var.aws_region
  account_id         = data.aws_caller_identity.current.account_id
}

# Lambda Module - Lambda Functions
module "lambda" {
  source = "./modules/lambda"

  project_name               = var.project_name
  environment                = var.environment
  uploads_bucket_name        = module.storage.uploads_bucket_name
  outputs_bucket_name        = module.storage.outputs_bucket_name
  metadata_table_name        = module.storage.metadata_table_name
  upload_lambda_role_arn     = module.iam.upload_lambda_role_arn
  processing_lambda_role_arn = module.iam.processing_lambda_role_arn
  uploads_bucket_arn         = module.storage.uploads_bucket_arn
}

# API Gateway Module - REST API
module "api_gateway" {
  source = "./modules/api_gateway"

  project_name       = var.project_name
  environment        = var.environment
  upload_lambda_arn  = module.lambda.upload_lambda_arn
  upload_lambda_name = module.lambda.upload_lambda_name
  aws_region         = var.aws_region
  account_id         = data.aws_caller_identity.current.account_id
}

# Dashboard Module - S3 Static Website with CloudFront
module "dashboard" {
  source = "./modules/dashboard"

  project_name           = var.project_name
  environment            = var.environment
  api_endpoint           = module.api_gateway.api_endpoint
  domain_name            = var.dashboard_domain_name
  acm_certificate_arn    = var.dashboard_acm_certificate_arn
  route53_zone_id        = var.dashboard_route53_zone_id
  cloudfront_price_class = var.cloudfront_price_class
}
