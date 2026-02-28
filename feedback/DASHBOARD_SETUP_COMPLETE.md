# Dashboard Deployment Setup - Complete ✅

## What Was Done

Successfully created complete infrastructure and deployment setup for the React dashboard with S3 + CloudFront hosting.

## Files Created

### Terraform Infrastructure
1. **`infrastructure/terraform/modules/dashboard/main.tf`** - Dashboard infrastructure module
   - S3 bucket for static website hosting
   - CloudFront distribution with HTTPS
   - Origin Access Identity (OAI) for secure S3 access
   - Custom domain support (optional)
   - SPA routing support

2. **`infrastructure/terraform/modules/dashboard/variables.tf`** - Module variables
   - API endpoint configuration
   - Custom domain settings
   - CloudFront price class

3. **`infrastructure/terraform/modules/dashboard/outputs.tf`** - Module outputs
   - Dashboard URL
   - S3 bucket name
   - CloudFront distribution ID

### Deployment Scripts
4. **`dashboard/build-and-deploy.sh`** - Linux/Mac deployment script
5. **`dashboard/build-and-deploy.bat`** - Windows deployment script
6. **`infrastructure/deploy-all.sh`** - Complete deployment script (infrastructure + dashboard)
7. **`infrastructure/deploy-all.bat`** - Windows version of complete deployment

### Documentation
8. **`infrastructure/DASHBOARD_DEPLOYMENT.md`** - Comprehensive dashboard deployment guide
9. **`dashboard/README.md`** - Dashboard-specific documentation
10. **`dashboard/.env.example`** - Environment variable template

## Files Updated

### Terraform Configuration
1. **`infrastructure/terraform/main.tf`** - Added dashboard module
2. **`infrastructure/terraform/variables.tf`** - Added dashboard variables
3. **`infrastructure/terraform/outputs.tf`** - Added dashboard outputs
4. **`infrastructure/terraform/terraform.tfvars.example`** - Added dashboard config examples
5. **`infrastructure/terraform/environments/dev.tfvars`** - Added dashboard config
6. **`infrastructure/terraform/environments/staging.tfvars`** - Added dashboard config
7. **`infrastructure/terraform/environments/prod.tfvars`** - Added dashboard config

### Dashboard Configuration
8. **`dashboard/src/App.tsx`** - Already configured to use `VITE_API_ENDPOINT` environment variable ✅

### Documentation
9. **`infrastructure/terraform/README.md`** - Added dashboard module documentation
10. **`README.md`** - Updated deployment instructions
11. **`DOCUMENTATION_INDEX.md`** - Added dashboard deployment guide

## How to Deploy

### Option 1: Complete Deployment (Recommended)

Deploy everything at once:

```bash
# Linux/Mac
cd infrastructure
chmod +x deploy-all.sh
./deploy-all.sh dev

# Windows
cd infrastructure
deploy-all.bat dev
```

### Option 2: Step-by-Step Deployment

#### Step 1: Deploy Infrastructure

```bash
cd infrastructure/terraform
terraform init
terraform plan -var-file="environments/dev.tfvars"
terraform apply -var-file="environments/dev.tfvars"
```

#### Step 2: Get Deployment Values

```bash
terraform output api_endpoint
terraform output dashboard_bucket_name
terraform output cloudfront_distribution_id
```

#### Step 3: Deploy Dashboard

```bash
cd ../../dashboard

# Linux/Mac
chmod +x build-and-deploy.sh
./build-and-deploy.sh <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>

# Windows
build-and-deploy.bat <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>
```

### Example

```bash
./build-and-deploy.sh \
  https://abc123.execute-api.us-east-1.amazonaws.com/prod \
  pdf-splitter-service-dev-dashboard \
  E1234567890ABC
```

## What This Solves

### Problem
The dashboard was configured to connect to `http://localhost:4000`, but there was no backend server running locally, causing "Failed to fetch" errors.

### Solution
1. **Environment Variable Configuration**: Dashboard now uses `VITE_API_ENDPOINT` environment variable
2. **AWS Deployment**: Complete infrastructure for hosting dashboard on S3 + CloudFront
3. **Automated Deployment**: Scripts to build and deploy dashboard with correct API endpoint
4. **Production Ready**: HTTPS, CDN, custom domain support, SPA routing

## Infrastructure Created

When you deploy, Terraform will create:

- **S3 Bucket**: `{project_name}-{environment}-dashboard`
  - Static website hosting
  - Blocked public access (CloudFront only)
  - Versioning enabled

- **CloudFront Distribution**:
  - HTTPS enabled (redirect HTTP to HTTPS)
  - Origin Access Identity for secure S3 access
  - SPA routing (404/403 → index.html)
  - Caching optimized for static assets
  - Optional custom domain support

- **IAM Policies**:
  - CloudFront OAI access to S3 bucket

## Outputs After Deployment

After running `terraform apply`, you'll get:

```
api_endpoint = "https://abc123.execute-api.us-east-1.amazonaws.com/prod"
dashboard_bucket_name = "pdf-splitter-service-dev-dashboard"
dashboard_url = "https://d1234567890abc.cloudfront.net"
cloudfront_distribution_id = "E1234567890ABC"
```

## Next Steps

1. **Deploy to AWS**:
   ```bash
   cd infrastructure
   ./deploy-all.sh dev
   ```

2. **Access Dashboard**:
   - Open the `dashboard_url` from Terraform outputs
   - Upload a PDF file to test

3. **Monitor**:
   ```bash
   aws logs tail /aws/lambda/pdf-splitter-service-upload-dev --follow
   aws logs tail /aws/lambda/pdf-splitter-service-processing-dev --follow
   ```

4. **Update Dashboard** (when making changes):
   ```bash
   cd dashboard
   ./build-and-deploy.sh <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>
   ```

## Custom Domain (Optional)

To use a custom domain like `dashboard.example.com`:

1. **Request ACM Certificate** (in us-east-1):
   ```bash
   aws acm request-certificate \
     --domain-name dashboard.example.com \
     --validation-method DNS \
     --region us-east-1
   ```

2. **Validate Certificate** via DNS

3. **Update terraform.tfvars**:
   ```hcl
   dashboard_domain_name         = "dashboard.example.com"
   dashboard_acm_certificate_arn = "arn:aws:acm:us-east-1:123456789012:certificate/abc-123"
   dashboard_route53_zone_id     = "Z1234567890ABC"  # Optional
   ```

4. **Apply Terraform**:
   ```bash
   terraform apply -var-file="environments/dev.tfvars"
   ```

## Documentation

- **[infrastructure/DASHBOARD_DEPLOYMENT.md](infrastructure/DASHBOARD_DEPLOYMENT.md)** - Complete deployment guide
- **[dashboard/README.md](dashboard/README.md)** - Dashboard documentation
- **[infrastructure/terraform/README.md](infrastructure/terraform/README.md)** - Terraform details

## Cost Estimate

### Development Environment
- **S3**: < $1/month (minimal storage)
- **CloudFront**: Free tier covers 1TB/month
- **Total**: ~$1-5/month

### Production Environment
- **S3**: < $1/month
- **CloudFront**: ~$0.085/GB after free tier
- **Route53** (if custom domain): $0.50/month + $0.40/million queries
- **Total**: ~$5-20/month (depending on traffic)

## Security Features

✅ S3 bucket not publicly accessible
✅ CloudFront uses Origin Access Identity
✅ HTTPS enforced (redirect HTTP to HTTPS)
✅ TLS 1.2+ required
✅ SPA routing without exposing S3 structure
✅ Optional custom domain with ACM certificate

## Troubleshooting

### "Failed to fetch" Error
- Verify API endpoint is correct
- Check CORS configuration in API Gateway
- Test API: `curl https://your-api-endpoint/metadata`

### CloudFront Shows 403
- Verify S3 bucket policy allows CloudFront OAI
- Run `terraform apply` to fix configuration

### Changes Not Appearing
- Invalidate CloudFront cache:
  ```bash
  aws cloudfront create-invalidation \
    --distribution-id YOUR_ID \
    --paths "/*"
  ```

## Summary

✅ Dashboard infrastructure module created
✅ Deployment scripts created (Linux/Mac + Windows)
✅ Environment variables configured
✅ Documentation complete
✅ Terraform configuration updated
✅ Ready to deploy!

**You can now deploy the complete PDF Splitter Service to AWS with a production-ready dashboard!**
