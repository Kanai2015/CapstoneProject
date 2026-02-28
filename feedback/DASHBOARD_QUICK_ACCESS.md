# PDF Splitter Service - Quick Access Guide

## 🚀 Dashboard Access

**Dashboard URL:** https://d26s36npwly9tc.cloudfront.net

## 📡 API Endpoints

- **Upload PDF:** `POST https://btylet261k.execute-api.us-east-1.amazonaws.com/dev/upload`
- **Get Metadata:** `GET https://btylet261k.execute-api.us-east-1.amazonaws.com/dev/metadata`

## 🗂️ AWS Resources

### S3 Buckets
- **Dashboard:** `pdf-splitter-service-dev-dashboard`
- **Uploads:** `pdf-splitter-service-uploads-dev-641747486325`
- **Outputs:** `pdf-splitter-service-outputs-dev-641747486325`

### Lambda Functions
- **Upload:** `pdf-splitter-service-upload-dev`
- **Processing:** `pdf-splitter-service-processing-dev`

### DynamoDB Table
- **Metadata:** `pdf-splitter-service-metadata-dev`

### CloudFront
- **Distribution ID:** `E27U4M783LMTZA`
- **Domain:** `d26s36npwly9tc.cloudfront.net`

## 📊 Monitoring

### View Lambda Logs
```bash
# Upload Lambda
aws logs tail /aws/lambda/pdf-splitter-service-upload-dev --follow

# Processing Lambda
aws logs tail /aws/lambda/pdf-splitter-service-processing-dev --follow
```

### Check S3 Buckets
```bash
# List uploaded PDFs
aws s3 ls s3://pdf-splitter-service-uploads-dev-641747486325/ --recursive

# List output PDFs
aws s3 ls s3://pdf-splitter-service-outputs-dev-641747486325/ --recursive
```

### Query DynamoDB
```bash
# Scan all metadata records
aws dynamodb scan --table-name pdf-splitter-service-metadata-dev
```

## 🔄 Update Dashboard

```bash
cd dashboard

# Build with API endpoint
set VITE_API_ENDPOINT=https://btylet261k.execute-api.us-east-1.amazonaws.com/dev
npm run build

# Deploy to S3
aws s3 sync dist/ s3://pdf-splitter-service-dev-dashboard/ --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id E27U4M783LMTZA --paths "/*"
```

## 🧪 Test the Service

### Using the Dashboard
1. Open https://d26s36npwly9tc.cloudfront.net
2. Drag and drop a PDF file or click to upload
3. Wait for processing to complete
4. View results in the metadata table

### Using cURL
```bash
# Upload a PDF
curl -X POST https://btylet261k.execute-api.us-east-1.amazonaws.com/dev/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test.pdf"

# Get metadata
curl https://btylet261k.execute-api.us-east-1.amazonaws.com/dev/metadata
```

## 🛠️ Troubleshooting

### Dashboard not loading
- Wait 5-10 minutes for CloudFront to fully deploy
- Check distribution status: `aws cloudfront get-distribution --id E27U4M783LMTZA --query "Distribution.Status"`

### Upload failing
- Check browser console for errors
- Verify file is a valid PDF under 5 MB
- Check Lambda logs for errors

### Processing stuck
- Check Processing Lambda logs
- Verify S3 event notification is configured
- Check Lambda execution role permissions

## 🗑️ Cleanup

To remove all resources:
```bash
cd infrastructure/terraform
terraform destroy -var-file="environments/dev.tfvars" -auto-approve
```

---

**Environment:** Development (dev)  
**Region:** us-east-1  
**Deployed:** February 4, 2026
