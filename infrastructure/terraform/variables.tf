# PDF Splitter Service - Variables

variable "project_name" {
  description = "Project name for resource naming and tagging"
  type        = string
  default     = "pdf-splitter-service"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "aws_region" {
  description = "AWS region for resource deployment"
  type        = string
  default     = "us-east-1"
}

# Dashboard Configuration
variable "dashboard_domain_name" {
  description = "Custom domain name for the dashboard (optional)"
  type        = string
  default     = null
}

variable "dashboard_acm_certificate_arn" {
  description = "ACM certificate ARN for custom domain (required if dashboard_domain_name is set)"
  type        = string
  default     = null
}

variable "dashboard_route53_zone_id" {
  description = "Route53 hosted zone ID for custom domain (optional)"
  type        = string
  default     = null
}

variable "cloudfront_price_class" {
  description = "CloudFront price class (PriceClass_All, PriceClass_200, PriceClass_100)"
  type        = string
  default     = "PriceClass_100"
}
