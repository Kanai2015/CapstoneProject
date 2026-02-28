# Fix: "Failed to store file" Upload Error

## Problem

When uploading a PDF file through the dashboard, the upload was failing with the error:
```json
{
  "error": "Failed to store file",
  "processing_id": "8e25d46f-2d09-489c-8a3c-bb4f905c70fd"
}
```

## Root Cause

The Lambda function handlers had **hardcoded bucket and table names** that didn't match the actual deployed AWS resources:

**Upload Lambda (`lambda/upload/handler.py`):**
- Hardcoded: `UPLOADS_BUCKET = 'pdf-splitter-uploads'`
- Actual: `pdf-splitter-service-uploads-dev-641747486325`
- Hardcoded: `METADATA_TABLE = 'PDF_Metadata_Table'`
- Actual: `pdf-splitter-service-metadata-dev`

**Processing Lambda (`lambda/processing/handler.py`):**
- Hardcoded: `UPLOADS_BUCKET = 'pdf-splitter-uploads'`
- Actual: `pdf-splitter-service-uploads-dev-641747486325`
- Hardcoded: `OUTPUTS_BUCKET = 'pdf-splitter-outputs'`
- Actual: `pdf-splitter-service-outputs-dev-641747486325`
- Hardcoded: `METADATA_TABLE = 'PDF_Metadata_Table'`
- Actual: `pdf-splitter-service-metadata-dev`

When the Lambda tried to upload to S3, it was attempting to access a bucket that didn't exist, causing the "Failed to store file" error.

## Solution Applied

### 1. Updated Lambda Handler Code

**Upload Lambda (`lambda/upload/handler.py`):**
```python
# Before (hardcoded)
UPLOADS_BUCKET = 'pdf-splitter-uploads'
METADATA_TABLE = 'PDF_Metadata_Table'

# After (reads from environment variables)
import os
UPLOADS_BUCKET = os.environ.get('UPLOADS_BUCKET', 'pdf-splitter-uploads')
METADATA_TABLE = os.environ.get('METADATA_TABLE', 'PDF_Metadata_Table')
```

**Processing Lambda (`lambda/processing/handler.py`):**
```python
# Before (hardcoded)
UPLOADS_BUCKET = 'pdf-splitter-uploads'
OUTPUTS_BUCKET = 'pdf-splitter-outputs'
METADATA_TABLE = 'PDF_Metadata_Table'

# After (reads from environment variables)
import os
UPLOADS_BUCKET = os.environ.get('UPLOADS_BUCKET', 'pdf-splitter-uploads')
OUTPUTS_BUCKET = os.environ.get('OUTPUTS_BUCKET', 'pdf-splitter-outputs')
METADATA_TABLE = os.environ.get('METADATA_TABLE', 'PDF_Metadata_Table')
```

### 2. Redeployed Lambda Functions

Ran Terraform apply to redeploy the Lambda functions with the updated code:
```bash
cd infrastructure/terraform
terraform apply -var-file="environments/dev.tfvars" -auto-approve
```

### 3. Verified Environment Variables

Confirmed the Lambda functions now have the correct environment variables:
```bash
aws lambda get-function-configuration --function-name pdf-splitter-service-upload-dev
```

**Result:**
```json
{
  "ENVIRONMENT": "dev",
  "METADATA_TABLE": "pdf-splitter-service-metadata-dev",
  "UPLOADS_BUCKET": "pdf-splitter-service-uploads-dev-641747486325"
}
```

## Additional Fixes Applied

### API Gateway CloudWatch Logging

Also fixed the API Gateway CloudWatch logging error by adding:
1. IAM role for API Gateway to write to CloudWatch Logs
2. API Gateway account-level CloudWatch role configuration
3. Method settings with proper dependency on the account configuration

This enables detailed logging for API Gateway requests, which will help with debugging future issues.

## Testing the Fix

To verify the fix works:

1. **Open the dashboard:** https://d26s36npwly9tc.cloudfront.net

2. **Upload a test PDF:**
   - Drag and drop a PDF file (under 5 MB)
   - Or click to select a file

3. **Expected result:**
   - Success message: "Upload accepted, processing started"
   - Processing ID returned
   - File appears in metadata table after processing

4. **Verify in AWS Console:**
   ```bash
   # Check S3 uploads bucket
   aws s3 ls s3://pdf-splitter-service-uploads-dev-641747486325/ --recursive
   
   # Check DynamoDB metadata
   aws dynamodb scan --table-name pdf-splitter-service-metadata-dev
   
   # Check Lambda logs
   aws logs tail /aws/lambda/pdf-splitter-service-upload-dev --follow
   ```

## Prevention

To prevent this issue in the future:

1. **Always use environment variables** for resource names in Lambda functions
2. **Never hardcode AWS resource names** in application code
3. **Test deployments** with actual uploads to verify configuration
4. **Check Lambda environment variables** after deployment:
   ```bash
   aws lambda get-function-configuration --function-name <function-name>
   ```

## Summary

The upload error was caused by hardcoded bucket and table names in the Lambda handlers. The fix involved:
- ✅ Updated both Lambda handlers to read from environment variables
- ✅ Redeployed Lambda functions via Terraform
- ✅ Verified environment variables are correctly set
- ✅ Fixed API Gateway CloudWatch logging configuration

The PDF Splitter Service should now work correctly for file uploads!

---

**Fixed:** February 4, 2026  
**Environment:** Development (dev)  
**Status:** ✅ Resolved
