# Dashboard Deployment Guide

This guide explains how to deploy the React dashboard to AWS using S3 and CloudFront.

## Overview

The dashboard is deployed as a static website hosted on S3 and served through CloudFront CDN. The Terraform configuration automatically creates:

- **S3 Bucket**: Stores the built dashboard files
- **CloudFront Distribution**: Serves the dashboard with HTTPS and caching
- **Origin Access Identity (OAI)**: Securely connects CloudFront to S3
- **Custom Domain Support**: Optional custom domain with ACM certificate

## Prerequisites

1. **AWS CLI** installed and configured
2. **Terraform** installed (>= 1.0)
3. **Node.js** and npm installed
4. **API Gateway deployed** (the dashboard needs the API endpoint)

## Deployment Steps

### Step 1: Deploy Infrastructure with Terraform

First, deploy the complete infrastructure including the dashboard module:

```bash
cd infrastructure/terraform

# Initialize Terraform
terraform init

# Review the plan
terraform plan

# Apply the configuration
terraform apply
```

After deployment, Terraform will output important values:

```
api_endpoint = "https://abc123.execute-api.us-east-1.amazonaws.com/prod"
dashboard_bucket_name = "pdf-splitter-service-dev-dashboard"
dashboard_url = "https://d1234567890abc.cloudfront.net"
cloudfront_distribution_id = "E1234567890ABC"
```

**Save these values** - you'll need them for the next step.

### Step 2: Build and Deploy the Dashboard

Navigate to the dashboard directory and run the deployment script:

#### Linux/Mac:

```bash
cd ../../dashboard

# Make the script executable
chmod +x build-and-deploy.sh

# Run the deployment script
./build-and-deploy.sh \
  <API_ENDPOINT> \
  <S3_BUCKET> \
  <CLOUDFRONT_DISTRIBUTION_ID>
```

#### Windows:

```cmd
cd ..\..\dashboard

build-and-deploy.bat ^
  <API_ENDPOINT> ^
  <S3_BUCKET> ^
  <CLOUDFRONT_DISTRIBUTION_ID>
```

#### Example:

```bash
./build-and-deploy.sh \
  https://abc123.execute-api.us-east-1.amazonaws.com/prod \
  pdf-splitter-service-dev-dashboard \
  E1234567890ABC
```

### Step 3: Access the Dashboard

Open your browser and navigate to the CloudFront URL from the Terraform output:

```
https://d1234567890abc.cloudfront.net
```

The dashboard should now be live and connected to your API Gateway endpoint!

## Manual Deployment (Alternative)

If you prefer to deploy manually without the script:

### 1. Build the Dashboard

```bash
cd dashboard

# Set the API endpoint
export VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod

# Build
npm run build
```

### 2. Upload to S3

```bash
aws s3 sync dist/ s3://your-dashboard-bucket/ --delete
```

### 3. Invalidate CloudFront Cache

```bash
aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

## Custom Domain Setup (Optional)

To use a custom domain like `dashboard.example.com`:

### 1. Request ACM Certificate

In the **us-east-1** region (required for CloudFront):

```bash
aws acm request-certificate \
  --domain-name dashboard.example.com \
  --validation-method DNS \
  --region us-east-1
```

### 2. Validate the Certificate

Follow the DNS validation instructions in the ACM console.

### 3. Update Terraform Variables

Create or update `terraform.tfvars`:

```hcl
dashboard_domain_name           = "dashboard.example.com"
dashboard_acm_certificate_arn   = "arn:aws:acm:us-east-1:123456789012:certificate/abc-123"
dashboard_route53_zone_id       = "Z1234567890ABC"  # Optional, for automatic DNS
```

### 4. Apply Terraform

```bash
terraform apply
```

### 5. Update DNS (if not using Route53)

If you're not using Route53 or didn't provide the zone ID, manually create a CNAME record:

```
dashboard.example.com -> d1234567890abc.cloudfront.net
```

## Environment Variables

The dashboard uses Vite's environment variable system. Variables must be prefixed with `VITE_`:

- **VITE_API_ENDPOINT**: API Gateway endpoint URL (required)

### Local Development

Create a `.env.local` file:

```bash
VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod
```

### Production Build

Set the environment variable before building:

```bash
export VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod
npm run build
```

## Updating the Dashboard

When you make changes to the dashboard code:

1. **Build and deploy** using the script (recommended):
   ```bash
   ./build-and-deploy.sh <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>
   ```

2. **Or manually**:
   ```bash
   npm run build
   aws s3 sync dist/ s3://your-bucket/ --delete
   aws cloudfront create-invalidation --distribution-id YOUR_ID --paths "/*"
   ```

## Troubleshooting

### Dashboard shows "Failed to fetch"

**Cause**: The API endpoint is incorrect or not accessible.

**Solution**:
1. Verify the API endpoint in Terraform outputs: `terraform output api_endpoint`
2. Test the API endpoint: `curl https://your-api-endpoint/metadata`
3. Check CORS configuration in API Gateway
4. Rebuild the dashboard with the correct endpoint

### CloudFront shows 403 Forbidden

**Cause**: S3 bucket policy or OAI configuration issue.

**Solution**:
1. Verify the bucket policy allows CloudFront OAI access
2. Check that public access is blocked on the S3 bucket
3. Run `terraform apply` to fix the configuration

### Changes not appearing after deployment

**Cause**: CloudFront cache not invalidated.

**Solution**:
```bash
aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

### Custom domain not working

**Cause**: DNS not configured or certificate not validated.

**Solution**:
1. Verify ACM certificate is validated and in us-east-1
2. Check DNS records point to CloudFront distribution
3. Wait for DNS propagation (can take up to 48 hours)

## Cost Considerations

### S3 Storage
- Minimal cost for static files (typically < $1/month)

### CloudFront
- Free tier: 1 TB data transfer out per month
- After free tier: ~$0.085 per GB
- Typical dashboard: < $5/month for moderate traffic

### Route53 (if using custom domain)
- Hosted zone: $0.50/month
- Queries: $0.40 per million queries

## Security Best Practices

1. **S3 Bucket**: Keep public access blocked (CloudFront uses OAI)
2. **CloudFront**: Always use HTTPS (redirect-to-https enabled)
3. **API Endpoint**: Ensure CORS is properly configured
4. **ACM Certificate**: Use AWS Certificate Manager for free SSL/TLS
5. **CloudFront**: Consider adding AWS WAF for additional protection

## Next Steps

- Set up CI/CD pipeline for automatic deployments
- Configure CloudWatch alarms for monitoring
- Add AWS WAF rules for security
- Set up custom error pages
- Configure CloudFront logging for analytics
