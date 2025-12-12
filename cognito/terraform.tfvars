# Copy this file to terraform.tfvars and update the values

aws_region  = "us-east-1"
app_name    = "fastapi-htmx-app"
environment = "dev"

# This must be globally unique across all AWS accounts
cognito_domain_prefix = "fastapi-htmx-app-auth"

# Update these URLs to match your application
callback_urls = [
  "http://localhost:8080/auth/callback",
  "https://your-domain.com/auth/callback"
]

logout_urls = [
  "http://localhost:8080/",
  "https://your-domain.com/"
]

# Test User Configuration (for development)
create_test_user   = true
test_user_email    = "test@example.com"
test_user_password = "TestPass123!"
