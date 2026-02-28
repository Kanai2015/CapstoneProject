# Infrastructure Summary

## Overview

The PDF Splitter Service infrastructure is deployed using modular Terraform configurations that follow AWS best practices for security, scalability, and maintainability.

## Architecture Components

### Storage Layer
- **S3 Uploads Bucket**: Stores original uploaded PDFs with versioning and encryption
- **S3 Outputs Bucket**: Stores split PDF files with versioning and encryption
- **DynamoDB Table**: Stores metadata with on-demand billing and point-in-time recovery

### Compute Layer
- **Upload Lambda**: Handles PDF uploads and metadata queries (Python 3.11, 256 MB, 10s timeout)
- **Processing Lambda**: Splits PDFs at blank pages (Python 3.11, 1024 MB, 60s timeout)

### API Layer
- **API Gateway REST API**: Exposes /upload (POST) and /metadata (GET) endpoints with CORS support

### Security
- **IAM Roles**: Least-privilege permissions for each Lambda function
- **Encryption**: S3 and DynamoDB use encryption at rest
- **Public Access**: Blocked on all S3 buckets

## Terraform Modules

### 1. storage module
Creates S3 buckets and DynamoDB table with:
- Versioning enabled
- Encryption at rest
- Lifecycle policies
- Point-in-time recovery (DynamoDB)
- Public access blocked

### 2. iam module
Creates IAM roles with:
- Lambda execution permissions
- S3 read/write permissions (scoped to specific buckets)
- DynamoDB read/write permissions
- CloudWatch Logs permissions

### 3. lambda module
Deploys Lambda functions with:
- Python 3.11 runtime
- Environment variables for bucket/table names
- CloudWatch log groups with retention
- S3 event notification configuration
- Automatic packaging from source

### 4. api_gateway module
Creates REST API with:
- /upload and /metadata endpoints
- CORS support (OPTIONS methods)
- Lambda proxy integration
- API deployment and stage

## Deployment Method

### Terraform Configuration
Automated deployment using Terraform that:
1. Initializes Terraform backend
2. Plans infrastructure changes
3. Creates/updates all resources
4. Configures dependencies automatically
5. Outputs API endpoints

### Command
```bash
cd infrastructure/terraform
terraform init
terraform apply -var-file="environments/dev.tfvars"
```

## Resource Naming Convention

All resources follow a consistent naming pattern:
```
{ProjectName}-{ResourceType}-{Environment}-{AccountId}
```

Examples:
- `pdf-splitter-service-uploads-dev-123456789012`
- `pdf-splitter-service-metadata-dev`
- `pdf-splitter-service-upload-dev`

## Stack Dependencies

```
storage module (no dependencies)
    ↓
iam module (depends on storage outputs)
    ↓
lambda module (depends on storage + iam outputs)
    ↓
api_gateway module (depends on lambda outputs)
```

Terraform automatically manages dependencies through module outputs and inputs.

## Environment Variables

Required for deployment:
- `project_name`: Project identifier (default: pdf-splitter-service)
- `environment`: Environment name (dev, staging, prod)
- `aws_region`: AWS region (default: us-east-1)

Set via Terraform variables files in `environments/` directory.

## Cost Optimization

- **DynamoDB**: On-demand billing (pay per request)
- **Lambda**: Pay per invocation and execution time
- **S3**: Lifecycle policies to delete old files
- **API Gateway**: Pay per API call
- **CloudWatch Logs**: 30-day retention to manage costs

## Security Features

1. **Encryption at Rest**: All data encrypted in S3 and DynamoDB
2. **Least Privilege IAM**: Roles have minimal required permissions
3. **Public Access Blocked**: S3 buckets not publicly accessible
4. **CORS Configured**: API Gateway allows browser access
5. **CloudWatch Logging**: All operations logged for audit

## Monitoring and Observability

- **CloudWatch Logs**: Lambda execution logs with 30-day retention
- **CloudWatch Metrics**: Lambda invocations, errors, duration
- **S3 Metrics**: Bucket storage and request metrics
- **DynamoDB Metrics**: Read/write capacity and throttling
- **API Gateway Metrics**: Request count, latency, errors

## Scalability

- **Lambda**: Automatically scales with concurrent invocations
- **DynamoDB**: On-demand billing scales automatically
- **S3**: Unlimited storage capacity
- **API Gateway**: Handles high request volumes

## High Availability

- **Multi-AZ**: All services are multi-AZ by default
- **S3 Versioning**: Protects against accidental deletion
- **DynamoDB PITR**: Point-in-time recovery for data protection
- **Lambda Retries**: Automatic retry on failures

## Compliance

- **Encryption**: Data encrypted at rest and in transit
- **Logging**: All operations logged to CloudWatch
- **Access Control**: IAM roles enforce least privilege
- **Audit Trail**: CloudFormation tracks all infrastructure changes

## Deployment Time

- **Initial Deployment**: ~3-5 minutes
- **Updates**: ~1-3 minutes (only changed resources)
- **Rollback**: Automatic via Terraform state

## Multi-Environment Support

Deploy to multiple environments using environment-specific variable files:
- Development: `terraform apply -var-file="environments/dev.tfvars"`
- Staging: `terraform apply -var-file="environments/staging.tfvars"`
- Production: `terraform apply -var-file="environments/prod.tfvars"`

Each environment has isolated resources with no cross-environment dependencies.

## State Management

- **Local State**: Default, stored in `terraform.tfstate`
- **Remote State**: Recommended for teams, use S3 backend with DynamoDB locking
- **State Locking**: Prevents concurrent modifications
- **State Versioning**: S3 versioning enables rollback

## Maintenance

### Updating Lambda Code
1. Update Lambda function code
2. Run `terraform apply` to redeploy
3. Terraform detects code changes via hash

### Updating Infrastructure
1. Modify Terraform configuration
2. Run `terraform plan` to preview changes
3. Run `terraform apply` to apply changes
4. Terraform applies only necessary changes

### Monitoring Costs
```bash
aws ce get-cost-and-usage \
    --time-period Start=2024-01-01,End=2024-01-31 \
    --granularity MONTHLY \
    --metrics BlendedCost \
    --filter file://cost-filter.json
```

Or use Terraform to track resource costs via tags.

## Disaster Recovery

- **S3 Versioning**: Recover deleted or overwritten files
- **DynamoDB PITR**: Restore table to any point in last 35 days
- **Terraform State**: Recreate entire infrastructure from configuration
- **State Backup**: S3 versioning protects Terraform state
- **Backup Strategy**: Regular exports of DynamoDB data

## Documentation

- `terraform/README.md`: Terraform module details and usage
- `QUICK_START.md`: 5-minute deployment guide
- `DEPLOYMENT.md`: Comprehensive deployment documentation
- `aws-resources.md`: AWS resource specifications

## Support and Troubleshooting

Common issues and solutions documented in:
- `DEPLOYMENT.md` - Troubleshooting section
- `terraform/README.md` - Module-specific issues
- CloudWatch Logs - Runtime errors and debugging
