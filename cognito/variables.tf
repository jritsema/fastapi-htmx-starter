variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "app_name" {
  description = "Application name"
  type        = string
  default     = "fastapi-htmx-app"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "cognito_domain_prefix" {
  description = "Cognito domain prefix (must be globally unique)"
  type        = string
  default     = "fastapi-htmx-app-auth"
}

variable "callback_urls" {
  description = "List of callback URLs"
  type        = list(string)
  default = [
    "http://localhost:8080/auth/callback",
    "https://your-domain.com/auth/callback"
  ]
}

variable "logout_urls" {
  description = "List of logout URLs"
  type        = list(string)
  default = [
    "http://localhost:8080/",
    "https://your-domain.com/"
  ]
}

variable "create_test_user" {
  description = "Whether to create a test user for development"
  type        = bool
  default     = true
}

variable "test_user_email" {
  description = "Email for the test user"
  type        = string
  default     = "test@example.com"
}

variable "test_user_password" {
  description = "Password for the test user"
  type        = string
  default     = "TestPass123!"
  sensitive   = true
}
