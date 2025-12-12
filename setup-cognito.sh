#!/bin/bash

# Setup script for Cognito authentication

echo "🚀 Setting up Cognito authentication for FastAPI HTMX app"
echo ""

# Check if AWS CLI is configured
if ! aws sts get-caller-identity &> /dev/null; then
    echo "❌ AWS CLI not configured. Please run 'aws configure' first."
    exit 1
fi

echo "✅ AWS CLI configured"

# Navigate to cognito directory
cd cognito

# Check if terraform.tfvars exists
if [ ! -f "terraform.tfvars" ]; then
    echo "📝 Creating terraform.tfvars from example..."
    cp terraform.tfvars.example terraform.tfvars
    echo ""
    echo "⚠️  Please edit cognito/terraform.tfvars with your values:"
    echo "   - Update cognito_domain_prefix to be globally unique"
    echo "   - Update callback_urls with your actual domain"
    echo ""
    echo "Press Enter when ready to continue..."
    read
fi

# Initialize and deploy Terraform
echo "🔧 Initializing Terraform..."
terraform init

echo ""
echo "📋 Planning Terraform deployment..."
terraform plan

echo ""
echo "🚀 Deploying Cognito infrastructure..."
terraform apply

# Get outputs and create .env file
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Cognito infrastructure deployed successfully!"
    echo ""
    echo "📝 Creating .env file with Cognito values..."

    cd ..

    # Extract Terraform outputs
    USER_POOL_ID=$(cd cognito && terraform output -raw user_pool_id)
    CLIENT_ID=$(cd cognito && terraform output -raw user_pool_client_id)
    DOMAIN=$(cd cognito && terraform output -raw user_pool_domain)
    LOGIN_URL=$(cd cognito && terraform output -raw login_url)

    # Create .env file
    cat > .env << EOF
# Cognito Configuration (generated from Terraform)
COGNITO_REGION=us-east-1
COGNITO_USER_POOL_ID=${USER_POOL_ID}
COGNITO_CLIENT_ID=${CLIENT_ID}
COGNITO_DOMAIN=${DOMAIN}

# Application Configuration
SECRET_KEY=$(openssl rand -base64 32)
PORT=8080
EOF

    echo "✅ .env file created with Cognito configuration"
    echo ""
    echo "🎉 Setup complete! You can now:"
    echo "   1. Run 'make start' to start the application"
    echo "   2. Visit http://localhost:8080"
    echo "   3. Test login at: ${LOGIN_URL}"
    echo ""
else
    echo "❌ Terraform deployment failed. Please check the errors above."
    exit 1
fi