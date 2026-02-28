# Deployment Guide

This guide provides instructions for deploying the PDF Splitter Service to AWS using Terraform.

## Prerequisites

- [Terraform](https://www.terraform.io/downloads.html) >= 1.0
- AWS Account with appropriate permissions
- AWS CLI installed and configured
- Python 3.11 installed
- Node.js 18+ installed (for dashboard)

## Architecture Overview

The infrastructure is deployed using modular Terraform configurations:

1. **storage** module - S3 buckets and DynamoDB table
2. **iam** module - IAM roles and policies for Lambda functions
3. **lambda** module - Lambda function definitions and S3 notifications
4. **api_gateway** module - API Gateway REST API

## Quick Start

### 1. Navigate to Terraform Directory

```bash
cd infrastructure/terraform
```

### 2. Initialize Terraform

```bash
terraform init
```

### 3. Create Variables File

```bash
# Copy example file
cp terraform.tfvars.example terraform.tfvars

# Or use environment-specific file
# For dev: use environments/dev.tfvars
# For staging: use environments/staging.tfvars
# For prod: use environments/prod.tfvars
```

### 4. Install Lambda Dependencies

```bash
# Upload Lambda
cd ../../lambda/upload
pip install -r requirements.txt -t .

# Processing Lambda
cd ../processing
pip install -r requirements.txt -t .

cd ../../infrastructure/terraform
```

### 5. Plan Deployment

```bash
terraform plan -var-file="environments/dev.tfvars"
```

### 6. Apply Configuration

```bash
terraform apply -var-file="environments/dev.tfvars"
```

### 7. Get Outputs

```bash
terraform output
```

The deployment will:
- Create storage infrastructure (S3 + DynamoDB)
- Create IAM roles with appropriate permissions
- Package and deploy Lambda functions
- Configure S3 event notifications
- Deploy API Gateway

## Manual Deployment Steps

If you prefer to deploy modules individually or understand the process:

### Step 1: Initialize Terraform

```bash
cd infrastructure/terraform
terraform init
```

### Step 2: Review the Plan

```bash
terraform plan -var-file="environments/dev.tfvars"
```

This shows what resources will be created without making changes.

### Step 3: Apply Configuration

```bash
terraform apply -var-file="environments/dev.tfvars"
```

Type `yes` when prompted to confirm.

### Step 4: View Outputs

```bash
terraform output
terraform output api_endpoint
```

## Terraform Modules

### Storage Module
Creates:
- S3 uploads bucket with versioning, encryption, lifecycle policies
- S3 outputs bucket with versioning, encryption, lifecycle policies
- DynamoDB metadata table with on-demand billing and PITR

### IAM Module
Creates:
- Upload Lambda IAM role with S3, DynamoDB, CloudWatch permissions
- Processing Lambda IAM role with S3, DynamoDB, CloudWatch permissions

### Lambda Module
Creates:
- Upload Lambda function (Python 3.11, 256 MB, 10s timeout)
- Processing Lambda function (Python 3.11, 1024 MB, 60s timeout)
- S3 event notification to trigger Processing Lambda
- CloudWatch log groups with 30-day retention

### API Gateway Module
Creates:
- REST API with /upload (POST) and /metadata (GET) endpoints
- CORS support (OPTIONS methods)
- Lambda proxy integration
- API deployment and stage

## Get API Endpoints

```bash
cd infrastructure/terraform
terraform output api_endpoint
terraform output upload_endpoint
terraform output metadata_endpoint
```

## Deploy React Dashboard

```bash
cd dashboard
npm install
npm run build

# Upload to S3 bucket configured for static website hosting
aws s3 sync dist/ s3://your-dashboard-bucket/ --delete
```

Update the API endpoint in the dashboard configuration to point to your API Gateway URL.

## Verification

1. **Test upload endpoint:**
```bash
API_ENDPOINT=$(cd infrastructure/terraform && terraform output -raw api_endpoint)
curl -X POST $API_ENDPOINT/upload -F "file=@test.pdf"
```

2. **Test metadata endpoint:**
```bash
API_ENDPOINT=$(cd infrastructure/terraform && terraform output -raw api_endpoint)
curl $API_ENDPOINT/metadata
```

3. **Open dashboard in browser and test file upload**

## Monitoring

- **CloudWatch Logs:** 
  - `/aws/lambda/pdf-splitter-service-upload-dev`
  - `/aws/lambda/pdf-splitter-service-processing-dev`
- **CloudWatch Metrics:** Lambda invocations, errors, duration
- **S3 Metrics:** Bucket storage and requests
- **DynamoDB Metrics:** Read/write capacity and throttling

## Updating the Infrastructure

To update existing infrastructure:

```bash
cd infrastructure/terraform

# Review changes
terraform plan -var-file="environments/dev.tfvars"

# Apply updates
terraform apply -var-file="environments/dev.tfvars"
```

Terraform will only update resources that have changed.

## Deleting the Infrastructure

To delete all resources:

```bash
cd infrastructure/terraform

# Empty S3 buckets first (required)
UPLOADS_BUCKET=$(terraform output -raw uploads_bucket_name)
OUTPUTS_BUCKET=$(terraform output -raw outputs_bucket_name)

aws s3 rm s3://$UPLOADS_BUCKET --recursive
aws s3 rm s3://$OUTPUTS_BUCKET --recursive

# Destroy infrastructure
terraform destroy -var-file="environments/dev.tfvars"
```

## Troubleshooting

- **Terraform init fails:** Check AWS credentials with `aws sts get-caller-identity`
- **Apply fails:** Review error messages and check IAM permissions
- **Lambda deployment fails:** Ensure dependencies are installed in Lambda directories
- **IAM permission errors:** Verify your AWS user/role has sufficient permissions
- **S3 notification not working:** Check Lambda permissions and CloudWatch logs
- **API Gateway errors:** Verify Lambda integration and test functions directly

## Multi-Environment Deployment

Deploy to different environments using environment-specific variable files:

```bash
# Development
terraform apply -var-file="environments/dev.tfvars"

# Staging
terraform apply -var-file="environments/staging.tfvars"

# Production
terraform apply -var-file="environments/prod.tfvars"
```

Each environment will have isolated resources with environment-specific naming.

## State Management

### Local State (Default)
Terraform stores state locally in `terraform.tfstate`.

### Remote State (Recommended for Teams)
Configure S3 backend in `main.tf`:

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

Create the backend resources:

```bash
# Create S3 bucket
aws s3 mb s3://your-terraform-state-bucket --region us-east-1
aws s3api put-bucket-versioning \
    --bucket your-terraform-state-bucket \
    --versioning-configuration Status=Enabled

# Create DynamoDB table for locking
aws dynamodb create-table \
    --table-name terraform-state-lock \
    --attribute-definitions AttributeName=LockID,AttributeType=S \
    --key-schema AttributeName=LockID,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST \
    --region us-east-1
```

Then migrate state:

```bash
terraform init -migrate-state
```
