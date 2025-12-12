# Cognito Authentication Infrastructure

This directory contains Terraform configuration to provision AWS Cognito resources for user authentication.

## Resources Created

- **Cognito User Pool**: Manages user accounts and authentication
- **Cognito User Pool Client**: Application client configuration
- **Cognito User Pool Domain**: Hosted UI domain for login/logout
- **Test User**: Automatically created for development (optional)

## Setup

1. **Configure AWS credentials** (one of the following):

   ```bash
   # Option 1: AWS CLI
   aws configure

   # Option 2: Environment variables
   export AWS_ACCESS_KEY_ID="your-access-key"
   export AWS_SECRET_ACCESS_KEY="your-secret-key"
   export AWS_DEFAULT_REGION="us-east-1"
   ```

2. **Create terraform.tfvars**:

   ```bash
   cp terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars with your values
   ```

3. **Deploy the infrastructure**:
   ```bash
   terraform init
   terraform plan
   terraform apply
   ```

## Important Notes

- The `cognito_domain_prefix` must be globally unique across all AWS accounts
- Update the `callback_urls` and `logout_urls` to match your application URLs
- The hosted UI will be available at: `https://{domain_prefix}.auth.{region}.amazoncognito.com`

## Outputs

After deployment, Terraform will output:

- User Pool ID
- User Pool Client ID
- Cognito domain URL
- Login URL for testing

## Test User (Development)

For development convenience, a test user is automatically created:

- **Email**: `test@example.com`
- **Password**: `TestPass123!`

### Viewing Test User Credentials

```bash
# View test user email
terraform output test_user_email

# View test user password (sensitive)
terraform output -raw test_user_password

# View complete login instructions
terraform output -raw test_user_login_instructions
```

### Disabling Test User for Production

Set `create_test_user = false` in your `terraform.tfvars`:

```hcl
create_test_user = false
```

## Testing

You can test the authentication flow by:

1. Using the test user credentials above, or
2. Visiting the login URL output by Terraform to create a new account
