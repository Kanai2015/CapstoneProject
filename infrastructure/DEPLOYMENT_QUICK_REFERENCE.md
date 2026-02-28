# Deployment Quick Reference

Quick command reference for deploying the PDF Splitter Service.

## Complete Deployment (One Command)

Deploy infrastructure + dashboard in one go:

```bash
# Linux/Mac
cd infrastructure
chmod +x deploy-all.sh
./deploy-all.sh dev

# Windows
cd infrastructure
deploy-all.bat dev
```

## Step-by-Step Deployment

### 1. Deploy Infrastructure

```bash
cd infrastructure/terraform

# Initialize
terraform init

# Plan
terraform plan -var-file="environments/dev.tfvars"

# Apply
terraform apply -var-file="environments/dev.tfvars"
```

### 2. Get Outputs

```bash
# All outputs
terraform output

# Specific outputs
terraform output api_endpoint
terraform output dashboard_bucket_name
terraform output cloudfront_distribution_id
terraform output dashboard_url
```

### 3. Deploy Dashboard

```bash
cd ../../dashboard

# Linux/Mac
chmod +x build-and-deploy.sh
./build-and-deploy.sh \
  $(cd ../infrastructure/terraform && terraform output -raw api_endpoint) \
  $(cd ../infrastructure/terraform && terraform output -raw dashboard_bucket_name) \
  $(cd ../infrastructure/terraform && terraform output -raw cloudfront_distribution_id)

# Windows
for /f "delims=" %i in ('cd ..\infrastructure\terraform ^& terraform output -raw api_endpoint') do set API=%i
for /f "delims=" %i in ('cd ..\infrastructure\terraform ^& terraform output -raw dashboard_bucket_name') do set BUCKET=%i
for /f "delims=" %i in ('cd ..\infrastructure\terraform ^& terraform output -raw cloudfront_distribution_id') do set DIST=%i
build-and-deploy.bat %API% %BUCKET% %DIST%
```

## Update Dashboard Only

When you make changes to the dashboard code:

```bash
cd dashboard

# Get values from Terraform
cd ../infrastructure/terraform
API_ENDPOINT=$(terraform output -raw api_endpoint)
BUCKET=$(terraform output -raw dashboard_bucket_name)
DIST_ID=$(terraform output -raw cloudfront_distribution_id)

# Deploy
cd ../../dashboard
./build-and-deploy.sh $API_ENDPOINT $BUCKET $DIST_ID
```

## Environment-Specific Deployments

### Development
```bash
terraform apply -var-file="environments/dev.tfvars"
```

### Staging
```bash
terraform apply -var-file="environments/staging.tfvars"
```

### Production
```bash
terraform apply -var-file="environments/prod.tfvars"
```

## Useful Commands

### View Logs
```bash
# Upload Lambda
aws logs tail /aws/lambda/pdf-splitter-service-upload-dev --follow

# Processing Lambda
aws logs tail /aws/lambda/pdf-splitter-service-processing-dev --follow
```

### Invalidate CloudFront Cache
```bash
aws cloudfront create-invalidation \
  --distribution-id $(cd infrastructure/terraform && terraform output -raw cloudfront_distribution_id) \
  --paths "/*"
```

### Test API Endpoints
```bash
# Get API endpoint
API_ENDPOINT=$(cd infrastructure/terraform && terraform output -raw api_endpoint)

# Test metadata endpoint
curl $API_ENDPOINT/metadata

# Test upload endpoint (requires multipart form data)
curl -X POST $API_ENDPOINT/upload \
  -F "file=@test.pdf"
```

### Empty S3 Buckets (Before Destroy)
```bash
# Get bucket names
UPLOADS_BUCKET=$(cd infrastructure/terraform && terraform output -raw uploads_bucket_name)
OUTPUTS_BUCKET=$(cd infrastructure/terraform && terraform output -raw outputs_bucket_name)
DASHBOARD_BUCKET=$(cd infrastructure/terraform && terraform output -raw dashboard_bucket_name)

# Empty buckets
aws s3 rm s3://$UPLOADS_BUCKET --recursive
aws s3 rm s3://$OUTPUTS_BUCKET --recursive
aws s3 rm s3://$DASHBOARD_BUCKET --recursive
```

### Destroy Infrastructure
```bash
cd infrastructure/terraform

# Empty S3 buckets first (see above)

# Destroy
terraform destroy -var-file="environments/dev.tfvars"
```

## Terraform Workspace Commands

If using workspaces:

```bash
# Create workspaces
terraform workspace new dev
terraform workspace new staging
terraform workspace new prod

# List workspaces
terraform workspace list

# Switch workspace
terraform workspace select dev

# Show current workspace
terraform workspace show
```

## Dashboard Development

### Local Development
```bash
cd dashboard

# Install dependencies
npm install

# Create .env.local
echo "VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod" > .env.local

# Run dev server
npm run dev
```

### Build Locally
```bash
cd dashboard

# Set API endpoint
export VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod

# Build
npm run build

# Preview
npm run preview
```

### Run Tests
```bash
cd dashboard

# Run all tests
npm test

# Run in watch mode
npm run test:watch
```

## Troubleshooting Commands

### Check AWS Credentials
```bash
aws sts get-caller-identity
```

### Check Terraform Version
```bash
terraform version
```

### Validate Terraform Configuration
```bash
cd infrastructure/terraform
terraform validate
```

### Format Terraform Files
```bash
cd infrastructure/terraform
terraform fmt -recursive
```

### Show Terraform State
```bash
cd infrastructure/terraform
terraform show
```

### List Terraform Resources
```bash
cd infrastructure/terraform
terraform state list
```

### Check Lambda Function
```bash
# Get function name
FUNCTION_NAME=pdf-splitter-service-upload-dev

# Get function configuration
aws lambda get-function --function-name $FUNCTION_NAME

# Invoke function
aws lambda invoke \
  --function-name $FUNCTION_NAME \
  --payload '{"test": "data"}' \
  response.json
```

### Check S3 Bucket
```bash
# List buckets
aws s3 ls

# List bucket contents
aws s3 ls s3://pdf-splitter-service-uploads-dev-123456789012/

# Get bucket policy
aws s3api get-bucket-policy --bucket pdf-splitter-service-uploads-dev-123456789012
```

### Check DynamoDB Table
```bash
# Describe table
aws dynamodb describe-table --table-name pdf-splitter-service-metadata-dev

# Scan table
aws dynamodb scan --table-name pdf-splitter-service-metadata-dev
```

### Check API Gateway
```bash
# Get API ID
API_ID=$(cd infrastructure/terraform && terraform output -raw api_id)

# Get API details
aws apigateway get-rest-api --rest-api-id $API_ID

# Get API resources
aws apigateway get-resources --rest-api-id $API_ID
```

### Check CloudFront Distribution
```bash
# Get distribution ID
DIST_ID=$(cd infrastructure/terraform && terraform output -raw cloudfront_distribution_id)

# Get distribution details
aws cloudfront get-distribution --id $DIST_ID

# List invalidations
aws cloudfront list-invalidations --distribution-id $DIST_ID
```

## Quick Links

- [Complete Deployment Guide](DEPLOYMENT.md)
- [Dashboard Deployment Guide](DASHBOARD_DEPLOYMENT.md)
- [Terraform README](terraform/README.md)
- [Main README](../README.md)
