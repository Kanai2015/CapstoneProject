# IAM Module - Roles and Policies

# Upload Lambda IAM Role
resource "aws_iam_role" "upload_lambda" {
  name = "${var.project_name}-upload-lambda-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = {
    Name      = "${var.project_name}-upload-lambda-role-${var.environment}"
    Component = "IAM"
  }
}

# Upload Lambda Policy
resource "aws_iam_role_policy" "upload_lambda" {
  name = "upload-lambda-policy"
  role = aws_iam_role.upload_lambda.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "S3UploadsBucketAccess"
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:GetObject"
        ]
        Resource = "${var.uploads_bucket_arn}/*"
      },
      {
        Sid    = "DynamoDBMetadataAccess"
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:Scan",
          "dynamodb:Query"
        ]
        Resource = var.metadata_table_arn
      },
      {
        Sid    = "CloudWatchLogsAccess"
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:${var.aws_region}:${var.account_id}:log-group:/aws/lambda/${var.project_name}-upload-*"
      }
    ]
  })
}

# Processing Lambda IAM Role
resource "aws_iam_role" "processing_lambda" {
  name = "${var.project_name}-processing-lambda-role-${var.environment}"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = {
    Name      = "${var.project_name}-processing-lambda-role-${var.environment}"
    Component = "IAM"
  }
}

# Processing Lambda Policy
resource "aws_iam_role_policy" "processing_lambda" {
  name = "processing-lambda-policy"
  role = aws_iam_role.processing_lambda.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "S3UploadsBucketReadAccess"
        Effect = "Allow"
        Action = [
          "s3:GetObject"
        ]
        Resource = "${var.uploads_bucket_arn}/*"
      },
      {
        Sid    = "S3OutputsBucketWriteAccess"
        Effect = "Allow"
        Action = [
          "s3:PutObject"
        ]
        Resource = "${var.outputs_bucket_arn}/*"
      },
      {
        Sid    = "DynamoDBMetadataUpdateAccess"
        Effect = "Allow"
        Action = [
          "dynamodb:UpdateItem",
          "dynamodb:GetItem"
        ]
        Resource = var.metadata_table_arn
      },
      {
        Sid    = "CloudWatchLogsAccess"
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:${var.aws_region}:${var.account_id}:log-group:/aws/lambda/${var.project_name}-processing-*"
      }
    ]
  })
}
