output "user_pool_id" {
  description = "Cognito User Pool ID"
  value       = aws_cognito_user_pool.main.id
}

output "user_pool_arn" {
  description = "Cognito User Pool ARN"
  value       = aws_cognito_user_pool.main.arn
}

output "user_pool_client_id" {
  description = "Cognito User Pool Client ID"
  value       = aws_cognito_user_pool_client.main.id
}

output "user_pool_domain" {
  description = "Cognito User Pool Domain"
  value       = aws_cognito_user_pool_domain.main.domain
}

output "cognito_domain_url" {
  description = "Full Cognito domain URL"
  value       = "https://${aws_cognito_user_pool_domain.main.domain}.auth.${var.aws_region}.amazoncognito.com"
}

output "login_url" {
  description = "Cognito hosted UI login URL"
  value       = "https://${aws_cognito_user_pool_domain.main.domain}.auth.${var.aws_region}.amazoncognito.com/login?client_id=${aws_cognito_user_pool_client.main.id}&response_type=code&scope=email+openid+profile&redirect_uri=${var.callback_urls[0]}"
}

# Test User Credentials (only shown if test user is created)
output "test_user_email" {
  description = "Test user email for development"
  value       = var.create_test_user ? var.test_user_email : null
}

output "test_user_password" {
  description = "Test user password for development"
  value       = var.create_test_user ? var.test_user_password : null
  sensitive   = true
}

output "test_user_login_instructions" {
  description = "Instructions for using the test user"
  value       = var.create_test_user ? "Use email: ${var.test_user_email} and password: ${var.test_user_password} to login" : null
  sensitive   = true
}
