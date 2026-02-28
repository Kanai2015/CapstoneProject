# Quick Start Guide

Deploy the PDF Splitter Service to AWS in 5 minutes using Terraform.

## Prerequisites

- [Terraform](https://www.terraform.io/downloads.html) >= 1.0
- AWS CLI configured with credentials
- Python 3.11 installed

## Step 1: Install Lambda Dependencies

```bash
# Upload Lambda
cd lambda/upload
pip install -r requirements.txt -t .

# Processing Lambda
cd ../processing
pip install -r requirements.txt -t .

cd ../..
```

## Step 2: Initialize Terraform

```bash
cd infrastructure/terraform
terraform init
```

## Step 3: Deploy Infrastructure

```bash
terraform apply -var-file="environments/dev.tfvars"
```

Type `yes` when prompted to confirm.

## Step 4: Get API Endpoints

```bash
terraform output
```

The output will show your API endpoints:
- `api_endpoint`: Base API URL
- `upload_endpoint`: Upload endpoint URL
- `metadata_endpoint`: Metadata endpoint URL

## Step 5: Test the API

**Upload a PDF:**
```bash
API_ENDPOINT=$(terraform output -raw api_endpoint)
curl -X POST $API_ENDPOINT/upload -F "file=@test.pdf"
```

**Get metadata:**
```bash
API_ENDPOINT=$(terraform output -raw api_endpoint)
curl $API_ENDPOINT/metadata
```

## What Gets Deployed

The deployment creates:

1. **Storage Layer**
   - S3 bucket for uploaded PDFs (with versioning, encryption, lifecycle policies)
   - S3 bucket for split PDFs (with versioning, encryption, lifecycle policies)
   - DynamoDB table for metadata (on-demand billing, PITR enabled)

2. **Compute Layer**
   - Upload Lambda function (handles uploads and metadata queries)
   - Processing Lambda function (splits PDFs)
   - S3 event notification (triggers Processing Lambda)

3. **API Layer**
   - API Gateway REST API with /upload and /metadata endpoints
   - CORS enabled for browser access

4. **Security**
   - IAM roles with least-privilege permissions
   - S3 buckets with encryption and public access blocked
   - DynamoDB with encryption enabled
   - CloudWatch logging for all operations

## Resource Names

All resources follow the pattern: `{project_name}-{resource_type}-{environment}-{account_id}`

Examples:
- `pdf-splitter-service-uploads-dev-123456789012`
- `pdf-splitter-service-metadata-dev`
- `pdf-splitter-service-upload-dev`

## Monitoring

View Lambda logs:
```bash
UPLOAD_LAMBDA=$(terraform output -raw upload_lambda_arn | awk -F: '{print $NF}')
PROCESSING_LAMBDA=$(terraform output -raw processing_lambda_arn | awk -F: '{print $NF}')

aws logs tail /aws/lambda/$UPLOAD_LAMBDA --follow
aws logs tail /aws/lambda/$PROCESSING_LAMBDA --follow
```

## Cleanup

To delete all resources:

```bash
# Empty S3 buckets first
UPLOADS_BUCKET=$(terraform output -raw uploads_bucket_name)
OUTPUTS_BUCKET=$(terraform output -raw outputs_bucket_name)

aws s3 rm s3://$UPLOADS_BUCKET --recursive
aws s3 rm s3://$OUTPUTS_BUCKET --recursive

# Destroy infrastructure
terraform destroy -var-file="environments/dev.tfvars"
```

## Troubleshooting

**Terraform init fails:**
- Check AWS credentials: `aws sts get-caller-identity`
- Verify Terraform version: `terraform version`

**Apply fails:**
- Review error messages in output
- Check IAM permissions for your AWS user/role
- Ensure Lambda dependencies are installed

**Lambda functions not working:**
- Check CloudWatch logs for errors
- Verify environment variables
- Test functions directly in AWS Console

**API returns errors:**
- Verify Lambda functions are deployed
- Check API Gateway integration
- Review CloudWatch logs

## Next Steps

- Deploy the React dashboard (see `dashboard/README.md`)
- Configure custom domain for API Gateway
- Set up CloudWatch alarms for monitoring
- Configure backup policies
- Set up CI/CD pipeline

## Support

For detailed documentation, see:
- `infrastructure/terraform/README.md` - Terraform module details
- `infrastructure/DEPLOYMENT.md` - Full deployment guide
- `infrastructure/aws-resources.md` - AWS resource specifications
