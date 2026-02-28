# Terraform Infrastructure

This directory contains Terraform modules for deploying the PDF Splitter Service infrastructure to AWS.

## Architecture

The infrastructure is organized into modular Terraform configurations:

```
terraform/
├── main.tf                 # Root module configuration
├── variables.tf            # Input variables
├── outputs.tf              # Output values
├── terraform.tfvars.example # Example variables file
├── environments/           # Environment-specific variables
│   ├── dev.tfvars
│   ├── staging.tfvars
│   └── prod.tfvars
└── modules/
    ├── storage/           # S3 buckets and DynamoDB
    ├── iam/               # IAM roles and policies
    ├── lambda/            # Lambda functions
    ├── api_gateway/       # API Gateway REST API
    └── dashboard/         # S3 + CloudFront for dashboard
```

## Modules

### 1. Storage Module (`modules/storage`)
Creates S3 buckets and DynamoDB table:
- S3 uploads bucket with versioning, encryption, lifecycle policies
- S3 outputs bucket with versioning, encryption, lifecycle policies
- DynamoDB metadata table with on-demand billing and PITR

### 2. IAM Module (`modules/iam`)
Creates IAM roles and policies:
- Upload Lambda role with S3, DynamoDB, CloudWatch permissions
- Processing Lambda role with S3, DynamoDB, CloudWatch permissions

### 3. Lambda Module (`modules/lambda`)
Deploys Lambda functions:
- Upload Lambda (Python 3.11, 256 MB, 10s timeout)
- Processing Lambda (Python 3.11, 1024 MB, 60s timeout)
- S3 event notification configuration
- CloudWatch log groups

### 4. API Gateway Module (`modules/api_gateway`)
Creates REST API:
- /upload endpoint (POST)
- /metadata endpoint (GET)
- CORS support
- Lambda integration

### 5. Dashboard Module (`modules/dashboard`)
Deploys React dashboard:
- S3 bucket for static website hosting
- CloudFront distribution with HTTPS
- Origin Access Identity (OAI) for secure S3 access
- Custom domain support (optional)
- SPA routing support

## Prerequisites

- [Terraform](https://www.terraform.io/downloads.html) >= 1.0
- AWS CLI configured with credentials
- Python 3.11 (for Lambda function dependencies)

## Quick Start

### 1. Initialize Terraform

```bash
cd infrastructure/terraform
terraform init
```

### 2. Create Variables File

```bash
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your values
```

Or use environment-specific files:

```bash
# Development
terraform init
terraform plan -var-file="environments/dev.tfvars"
terraform apply -var-file="environments/dev.tfvars"

# Staging
terraform plan -var-file="environments/staging.tfvars"
terraform apply -var-file="environments/staging.tfvars"

# Production
terraform plan -var-file="environments/prod.tfvars"
terraform apply -var-file="environments/prod.tfvars"
```

### 3. Plan Deployment

```bash
terraform plan
```

### 4. Apply Configuration

```bash
terraform apply
```

### 5. Get Outputs

```bash
terraform output
```

## Deployment Commands

### Initialize
```bash
terraform init
```

### Plan Changes
```bash
terraform plan -var-file="environments/dev.tfvars"
```

### Apply Changes
```bash
terraform apply -var-file="environments/dev.tfvars"
```

### Destroy Infrastructure
```bash
terraform destroy -var-file="environments/dev.tfvars"
```

### View Outputs
```bash
terraform output
terraform output -json
terraform output api_endpoint
```

### Format Code
```bash
terraform fmt -recursive
```

### Validate Configuration
```bash
terraform validate
```

## Variables

| Name | Description | Type | Default |
|------|-------------|------|---------|
| project_name | Project name for resource naming | string | pdf-splitter-service |
| environment | Environment name (dev, staging, prod) | string | dev |
| aws_region | AWS region for deployment | string | us-east-1 |
| dashboard_domain_name | Custom domain for dashboard (optional) | string | null |
| dashboard_acm_certificate_arn | ACM certificate ARN for custom domain | string | null |
| dashboard_route53_zone_id | Route53 zone ID for custom domain | string | null |
| cloudfront_price_class | CloudFront price class | string | PriceClass_100 |

## Outputs

| Name | Description |
|------|-------------|
| uploads_bucket_name | Name of the S3 bucket for uploaded PDFs |
| outputs_bucket_name | Name of the S3 bucket for output PDFs |
| metadata_table_name | Name of the DynamoDB table |
| upload_lambda_arn | ARN of the Upload Lambda function |
| processing_lambda_arn | ARN of the Processing Lambda function |
| api_endpoint | API Gateway endpoint URL |
| upload_endpoint | Upload endpoint URL |
| metadata_endpoint | Metadata endpoint URL |
| api_id | API Gateway REST API ID |
| dashboard_bucket_name | Name of the S3 bucket hosting the dashboard |
| dashboard_url | Dashboard URL (CloudFront or custom domain) |
| cloudfront_distribution_id | CloudFront distribution ID |
| cloudfront_domain_name | CloudFront distribution domain name |

## State Management

### Local State (Default)
By default, Terraform stores state locally in `terraform.tfstate`.

### Remote State (Recommended for Production)
Uncomment the backend configuration in `main.tf`:

```hcl
terraform {
  backend "s3" {
    bucket         = "your-terraform-state-bucket"
    key            = "pdf-splitter-service/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-state-lock"
  }
}
```

Create the S3 bucket and DynamoDB table:

```bash
# Create S3 bucket for state
aws s3 mb s3://your-terraform-state-bucket --region us-east-1
aws s3api put-bucket-versioning \
    --bucket your-terraform-state-bucket \
    --versioning-configuration Status=Enabled

# Create DynamoDB table for state locking
aws dynamodb create-table \
    --table-name terraform-state-lock \
    --attribute-definitions AttributeName=LockID,AttributeType=S \
    --key-schema AttributeName=LockID,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region us-east-1
```

Then initialize with the backend:

```bash
terraform init -migrate-state
```

## Multi-Environment Deployment

Deploy to multiple environments using workspace or separate state files:

### Option 1: Terraform Workspaces
```bash
# Create workspaces
terraform workspace new dev
terraform workspace new staging
terraform workspace new prod

# Switch between workspaces
terraform workspace select dev
terraform apply -var-file="environments/dev.tfvars"

terraform workspace select prod
terraform apply -var-file="environments/prod.tfvars"
```

### Option 2: Separate State Files
```bash
# Development
terraform apply -var-file="environments/dev.tfvars" \
    -state="terraform.dev.tfstate"

# Production
terraform apply -var-file="environments/prod.tfvars" \
    -state="terraform.prod.tfstate"
```

## Lambda Dependencies

The Lambda module automatically packages the Lambda functions from the `lambda/` directory. Ensure dependencies are installed:

```bash
# Upload Lambda
cd lambda/upload
pip install -r requirements.txt -t .

# Processing Lambda
cd lambda/processing
pip install -r requirements.txt -t .
```

Note: The Terraform archive provider will package the Lambda code, but external dependencies need to be installed in the source directory.

## Resource Naming

Resources follow this naming convention:
```
{project_name}-{resource_type}-{environment}-{account_id}
```

Examples:
- S3 Bucket: `pdf-splitter-service-uploads-dev-123456789012`
- DynamoDB Table: `pdf-splitter-service-metadata-dev`
- Lambda Function: `pdf-splitter-service-upload-dev`
- IAM Role: `pdf-splitter-service-upload-lambda-role-dev`

## Security Features

- **Encryption at Rest**: S3 and DynamoDB use encryption
- **Least Privilege IAM**: Roles have minimal required permissions
- **Public Access Blocked**: S3 buckets not publicly accessible
- **CORS Configured**: API Gateway allows browser access
- **CloudWatch Logging**: All operations logged

## Cost Optimization

- **DynamoDB**: On-demand billing (pay per request)
- **Lambda**: Pay per invocation and execution time
- **S3**: Lifecycle policies to delete old files
- **API Gateway**: Pay per API call
- **CloudWatch Logs**: 30-day retention

## Monitoring

View CloudWatch logs:
```bash
aws logs tail /aws/lambda/pdf-splitter-service-upload-dev --follow
aws logs tail /aws/lambda/pdf-splitter-service-processing-dev --follow
```

## Troubleshooting

### Terraform Init Fails
- Ensure AWS credentials are configured: `aws sts get-caller-identity`
- Check Terraform version: `terraform version`

### Apply Fails with Permission Errors
- Verify IAM permissions for your AWS user/role
- Ensure you have permissions to create IAM roles, Lambda functions, etc.

### Lambda Function Not Working
- Check CloudWatch logs for errors
- Verify environment variables are set correctly
- Ensure Lambda dependencies are installed

### S3 Notification Not Triggering
- Verify Lambda permission for S3 invocation
- Check S3 event notification configuration
- Review Processing Lambda logs

## Dashboard Deployment

After deploying the infrastructure, you need to build and deploy the React dashboard. See the detailed guide:

**[Dashboard Deployment Guide](../DASHBOARD_DEPLOYMENT.md)**

Quick steps:

1. Deploy infrastructure with Terraform (includes dashboard S3 + CloudFront)
2. Build and deploy the dashboard:
   ```bash
   cd ../../dashboard
   ./build-and-deploy.sh <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>
   ```
3. Access the dashboard at the CloudFront URL from Terraform outputs

The dashboard will be configured to connect to your deployed API Gateway endpoint.

### State Lock Errors
- If using remote state with DynamoDB locking, ensure the lock table exists
- Force unlock if needed: `terraform force-unlock <lock-id>`

## Best Practices

1. **Use Remote State**: Store state in S3 with DynamoDB locking
2. **Use Workspaces**: Separate environments with workspaces
3. **Version Control**: Commit `.tf` files, ignore `.tfstate` and `.tfvars`
4. **Plan Before Apply**: Always run `terraform plan` first
5. **Use Variables**: Parameterize configurations for reusability
6. **Tag Resources**: All resources are tagged automatically
7. **Enable Logging**: CloudWatch logs enabled for debugging

## Cleanup

To destroy all resources:

```bash
terraform destroy -var-file="environments/dev.tfvars"
```

Note: S3 buckets must be empty before destruction. Empty them first:

```bash
aws s3 rm s3://pdf-splitter-service-uploads-dev-ACCOUNT_ID --recursive
aws s3 rm s3://pdf-splitter-service-outputs-dev-ACCOUNT_ID --recursive
```

## Additional Resources

- [Terraform AWS Provider Documentation](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [Terraform Best Practices](https://www.terraform.io/docs/cloud/guides/recommended-practices/index.html)
- [AWS Lambda with Terraform](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/lambda_function)
