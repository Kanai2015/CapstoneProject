# IAM Module - Outputs

output "upload_lambda_role_arn" {
  description = "ARN of the Upload Lambda IAM role"
  value       = aws_iam_role.upload_lambda.arn
}

output "upload_lambda_role_name" {
  description = "Name of the Upload Lambda IAM role"
  value       = aws_iam_role.upload_lambda.name
}

output "processing_lambda_role_arn" {
  description = "ARN of the Processing Lambda IAM role"
  value       = aws_iam_role.processing_lambda.arn
}

output "processing_lambda_role_name" {
  description = "Name of the Processing Lambda IAM role"
  value       = aws_iam_role.processing_lambda.name
}
