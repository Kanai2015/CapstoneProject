# Security & Responsible AI Guidelines

## Security Principles

### Input Validation

- **Always validate file uploads**: Check file size (max 5 MB), format (PDF magic bytes), and content
- **Sanitize filenames**: Remove or escape special characters, prevent path traversal
- **Validate API inputs**: Check all request parameters, reject malformed data
- **Never trust user input**: Treat all external data as potentially malicious

### Data Protection

- **Encrypt data at rest**: Use S3 server-side encryption (SSE-S3 or SSE-KMS)
- **Encrypt data in transit**: Use HTTPS/TLS for all API communications
- **Secure credentials**: Never hardcode AWS credentials, use IAM roles
- **Environment variables**: Store sensitive config in environment variables, never in code
- **Secrets management**: Use AWS Secrets Manager or Parameter Store for sensitive data

### Access Control

- **Principle of least privilege**: Grant minimal IAM permissions required
- **Separate roles**: Each Lambda has its own IAM role with specific permissions
- **No public S3 buckets**: Block public access unless explicitly required
- **API authentication**: Implement API Gateway authentication (API keys, Cognito, IAM)
- **CORS configuration**: Restrict allowed origins, don't use wildcard `*` in production

### Logging & Monitoring

- **Log security events**: Failed validations, unauthorized access attempts
- **No sensitive data in logs**: Never log passwords, tokens, or PII
- **Use structured logging**: Include processing_id for traceability
- **CloudWatch alarms**: Set up alerts for unusual patterns or errors
- **Audit trails**: Track who accessed what and when

## Responsible AI Principles

### Privacy & Data Handling

- **Data minimization**: Only collect and process necessary data
- **Retention policies**: Define how long PDFs and metadata are stored
- **User consent**: Ensure users understand what happens to their data
- **Data deletion**: Implement mechanisms to delete user data on request
- **No unauthorized access**: PDFs should only be accessible to authorized users

### Transparency

- **Clear error messages**: Provide helpful feedback without exposing internals
- **Processing status**: Keep users informed about document processing state
- **System limitations**: Document file size limits, supported formats, processing time
- **No hidden processing**: Users should know PDFs are being split at blank pages

### Fairness & Bias

- **Consistent processing**: All PDFs processed using same logic regardless of source
- **No discriminatory logic**: Avoid rules that treat users differently based on protected attributes
- **Accessible UI**: Dashboard should be usable by people with disabilities (WCAG compliance)

### Safety & Reliability

- **Fail safely**: Handle errors gracefully, don't expose system internals
- **Rate limiting**: Prevent abuse through API throttling
- **Resource limits**: Prevent resource exhaustion (file size, processing time)
- **Idempotency**: Support retries without duplicate processing
- **Graceful degradation**: System should handle partial failures

### Accountability

- **Audit logs**: Track all operations for accountability
- **Error tracking**: Monitor and investigate failures
- **Version control**: Track all code and infrastructure changes
- **Documentation**: Maintain clear docs on system behavior and limitations
- **Incident response**: Have plan for security incidents or data breaches

## Code Security Practices

### Python (Lambda Functions)

```python
# ✅ Good: Validate input
if not file_bytes or len(file_bytes) > MAX_FILE_SIZE:
    return error_response(400, "Invalid file")

# ✅ Good: Use parameterized queries (DynamoDB)
table.put_item(Item={'id': processing_id, 'data': data})

# ❌ Bad: Never log sensitive data
print(f"Processing file: {file_content}")  # Don't do this

# ✅ Good: Log safely
print(f"[INFO] [{processing_id}] Processing file: {filename}")
```

### TypeScript (Dashboard)

```typescript
// ✅ Good: Sanitize user input
const sanitizedFilename = filename.replace(/[^a-zA-Z0-9.-]/g, '_');

// ✅ Good: Handle errors without exposing internals
catch (error) {
  setError('Failed to upload file. Please try again.');
  console.error('Upload error:', error); // Log details for debugging
}

// ❌ Bad: Don't expose API errors to users
catch (error) {
  setError(error.message); // Might expose internal details
}
```

### Terraform (Infrastructure)

```hcl
# ✅ Good: Block public access
resource "aws_s3_bucket_public_access_block" "uploads" {
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# ✅ Good: Enable encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "uploads" {
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# ✅ Good: Minimal IAM permissions
resource "aws_iam_role_policy" "lambda_policy" {
  policy = jsonencode({
    Statement = [{
      Effect = "Allow"
      Action = ["s3:GetObject"]  # Only what's needed
      Resource = "${aws_s3_bucket.uploads.arn}/*"
    }]
  })
}
```

## Security Checklist

Before deploying to production:

- [ ] All S3 buckets have public access blocked
- [ ] S3 buckets have encryption enabled
- [ ] IAM roles follow least privilege principle
- [ ] API Gateway has authentication enabled
- [ ] CORS is configured with specific origins (not `*`)
- [ ] CloudWatch logging is enabled for all Lambdas
- [ ] No secrets or credentials in code or version control
- [ ] Input validation is implemented for all endpoints
- [ ] Error messages don't expose internal details
- [ ] Rate limiting is configured on API Gateway
- [ ] CloudWatch alarms are set up for errors
- [ ] Backup and disaster recovery plan exists

## Incident Response

If a security issue is discovered:

1. **Contain**: Disable affected resources immediately
2. **Assess**: Determine scope and impact
3. **Notify**: Inform stakeholders and affected users
4. **Remediate**: Fix the vulnerability
5. **Document**: Record incident details and lessons learned
6. **Review**: Update security practices to prevent recurrence
