# Lambda Module - Outputs

output "upload_lambda_arn" {
  description = "ARN of the Upload Lambda function"
  value       = aws_lambda_function.upload.arn
}

output "upload_lambda_name" {
  description = "Name of the Upload Lambda function"
  value       = aws_lambda_function.upload.function_name
}

output "upload_lambda_invoke_arn" {
  description = "Invoke ARN of the Upload Lambda function"
  value       = aws_lambda_function.upload.invoke_arn
}

output "processing_lambda_arn" {
  description = "ARN of the Processing Lambda function"
  value       = aws_lambda_function.processing.arn
}

output "processing_lambda_name" {
  description = "Name of the Processing Lambda function"
  value       = aws_lambda_function.processing.function_name
}
