# AWS Infrastructure Requirements

## S3 Buckets

### S3_Uploads_Bucket
- **Purpose**: Store original uploaded PDFs
- **Event Notification**: Trigger Processing Lambda on object creation
- **Folder Structure**: `{YYYY-MM-DD}/{processing_id}/{filename}`
- **Content-Type**: `application/pdf`

### S3_Outputs_Bucket
- **Purpose**: Store split PDF files
- **Folder Structure**: `{YYYY-MM-DD}/{processing_id}/{filename}`
- **Content-Type**: `application/pdf`

## DynamoDB Table

### PDF_Metadata_Table
- **Partition Key**: `processing_id` (String)
- **Billing Mode**: On-demand
- **Attributes**:
  - processing_id (String)
  - original_filename (String)
  - file_size_bytes (Number)
  - processing_timestamp (String, ISO 8601)
  - output_count (Number)
  - s3_upload_key (String)
  - s3_output_prefix (String)
  - status (String: "processing", "completed", "failed")

## Lambda Functions

### Upload_Lambda
- **Runtime**: Python 3.11
- **Memory**: 256 MB
- **Timeout**: 10 seconds
- **Handler**: `handler.upload_handler`
- **IAM Permissions**:
  - S3: Read/Write on uploads bucket
  - DynamoDB: Read/Write on metadata table
  - CloudWatch Logs: Write

### Processing_Lambda
- **Runtime**: Python 3.11
- **Memory**: 1024 MB
- **Timeout**: 60 seconds
- **Handler**: `handler.processing_handler`
- **IAM Permissions**:
  - S3: Read on uploads bucket
  - S3: Write on outputs bucket
  - DynamoDB: Write on metadata table
  - CloudWatch Logs: Write
- **Trigger**: S3 event notification from uploads bucket

## API Gateway

### REST API
- **Endpoints**:
  - `POST /upload` → Upload_Lambda
  - `GET /metadata` → Upload_Lambda
- **CORS**: Enabled
- **Payload Limit**: 5 MB
- **Integration**: Lambda Proxy Integration

## IAM Roles

### Upload_Lambda_Role
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::uploads-bucket/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:Scan"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/PDF_Metadata_Table"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    }
  ]
}
```

### Processing_Lambda_Role
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject"
      ],
      "Resource": "arn:aws:s3:::uploads-bucket/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::outputs-bucket/*"
    },
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:UpdateItem"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/PDF_Metadata_Table"
    },
    {
      "Effect": "Allow",
      "Action": [
        "logs:CreateLogGroup",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": "arn:aws:logs:*:*:*"
    }
  ]
}
```

## CloudWatch Logs

### Log Groups
- `/aws/lambda/upload-lambda`
- `/aws/lambda/processing-lambda`

### Log Format
```
[{level}] [{processing_id}] {message}
```
