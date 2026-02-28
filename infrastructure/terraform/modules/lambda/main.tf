# Lambda Module - Lambda Functions

# Package Upload Lambda
data "archive_file" "upload_lambda" {
  type        = "zip"
  source_dir  = "${path.root}/../../lambda/upload"
  output_path = "${path.root}/.terraform/tmp/upload-lambda.zip"
  excludes    = ["tests", "__pycache__", "*.pyc", ".pytest_cache", "venv", "package"]
}

# Upload Lambda Function
resource "aws_lambda_function" "upload" {
  filename         = data.archive_file.upload_lambda.output_path
  function_name    = "${var.project_name}-upload-${var.environment}"
  role             = var.upload_lambda_role_arn
  handler          = "handler.upload_handler"
  source_code_hash = data.archive_file.upload_lambda.output_base64sha256
  runtime          = "python3.11"
  memory_size      = 256
  timeout          = 10

  environment {
    variables = {
      UPLOADS_BUCKET = var.uploads_bucket_name
      METADATA_TABLE = var.metadata_table_name
      ENVIRONMENT    = var.environment
    }
  }

  tags = {
    Name      = "${var.project_name}-upload-${var.environment}"
    Component = "Lambda"
  }
}

# Upload Lambda CloudWatch Log Group
resource "aws_cloudwatch_log_group" "upload_lambda" {
  name              = "/aws/lambda/${aws_lambda_function.upload.function_name}"
  retention_in_days = 30

  tags = {
    Name      = "${var.project_name}-upload-logs-${var.environment}"
    Component = "Logging"
  }
}

# Package Processing Lambda
data "archive_file" "processing_lambda" {
  type        = "zip"
  source_dir  = "${path.root}/../../lambda/processing"
  output_path = "${path.root}/.terraform/tmp/processing-lambda.zip"
  excludes    = ["tests", "__pycache__", "*.pyc", ".pytest_cache", "venv", "package"]
}

# Processing Lambda Function
resource "aws_lambda_function" "processing" {
  filename         = data.archive_file.processing_lambda.output_path
  function_name    = "${var.project_name}-processing-${var.environment}"
  role             = var.processing_lambda_role_arn
  handler          = "handler.processing_handler"
  source_code_hash = data.archive_file.processing_lambda.output_base64sha256
  runtime          = "python3.11"
  memory_size      = 1024
  timeout          = 60

  environment {
    variables = {
      UPLOADS_BUCKET = var.uploads_bucket_name
      OUTPUTS_BUCKET = var.outputs_bucket_name
      METADATA_TABLE = var.metadata_table_name
      ENVIRONMENT    = var.environment
    }
  }

  tags = {
    Name      = "${var.project_name}-processing-${var.environment}"
    Component = "Lambda"
  }
}

# Processing Lambda CloudWatch Log Group
resource "aws_cloudwatch_log_group" "processing_lambda" {
  name              = "/aws/lambda/${aws_lambda_function.processing.function_name}"
  retention_in_days = 30

  tags = {
    Name      = "${var.project_name}-processing-logs-${var.environment}"
    Component = "Logging"
  }
}

# S3 Bucket Notification to trigger Processing Lambda
resource "aws_s3_bucket_notification" "uploads" {
  bucket = var.uploads_bucket_name

  lambda_function {
    lambda_function_arn = aws_lambda_function.processing.arn
    events              = ["s3:ObjectCreated:*"]
    filter_suffix       = ".pdf"
  }

  depends_on = [aws_lambda_permission.s3_invoke_processing]
}

# Lambda Permission for S3 to invoke Processing Lambda
resource "aws_lambda_permission" "s3_invoke_processing" {
  statement_id  = "AllowS3Invoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.processing.function_name
  principal     = "s3.amazonaws.com"
  source_arn    = var.uploads_bucket_arn
}
