#!/bin/bash
# Complete Deployment Script for PDF Splitter Service

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================="
echo "PDF Splitter Service - Complete Deployment"
echo -e "==========================================${NC}\n"

# Check if environment is provided
if [ -z "$1" ]; then
    echo -e "${RED}Error: Environment is required${NC}"
    echo "Usage: ./deploy-all.sh <environment>"
    echo "Example: ./deploy-all.sh dev"
    exit 1
fi

ENVIRONMENT=$1
TFVARS_FILE="terraform/environments/${ENVIRONMENT}.tfvars"

# Check if tfvars file exists
if [ ! -f "$TFVARS_FILE" ]; then
    echo -e "${YELLOW}Warning: Environment file not found: $TFVARS_FILE${NC}"
    echo "Using default variables from terraform.tfvars"
    TFVARS_FILE=""
fi

# Step 1: Deploy Infrastructure
echo -e "${YELLOW}Step 1: Deploying Infrastructure with Terraform...${NC}"
cd terraform

terraform init

if [ -n "$TFVARS_FILE" ]; then
    terraform plan -var-file="../$TFVARS_FILE"
    terraform apply -var-file="../$TFVARS_FILE" -auto-approve
else
    terraform plan
    terraform apply -auto-approve
fi

if [ $? -ne 0 ]; then
    echo -e "${RED}Terraform deployment failed!${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Infrastructure deployed successfully${NC}\n"

# Step 2: Get Terraform Outputs
echo -e "${YELLOW}Step 2: Retrieving deployment information...${NC}"
API_ENDPOINT=$(terraform output -raw api_endpoint)
DASHBOARD_BUCKET=$(terraform output -raw dashboard_bucket_name)
CLOUDFRONT_DISTRIBUTION_ID=$(terraform output -raw cloudfront_distribution_id)
DASHBOARD_URL=$(terraform output -raw dashboard_url)

echo -e "${GREEN}✓ Deployment information retrieved${NC}"
echo -e "  API Endpoint: ${BLUE}$API_ENDPOINT${NC}"
echo -e "  Dashboard Bucket: ${BLUE}$DASHBOARD_BUCKET${NC}"
echo -e "  CloudFront Distribution: ${BLUE}$CLOUDFRONT_DISTRIBUTION_ID${NC}"
echo -e "  Dashboard URL: ${BLUE}$DASHBOARD_URL${NC}\n"

# Step 3: Build and Deploy Dashboard
echo -e "${YELLOW}Step 3: Building and deploying dashboard...${NC}"
cd ../../dashboard

# Make the script executable
chmod +x build-and-deploy.sh

# Run the deployment script
./build-and-deploy.sh "$API_ENDPOINT" "$DASHBOARD_BUCKET" "$CLOUDFRONT_DISTRIBUTION_ID"

if [ $? -ne 0 ]; then
    echo -e "${RED}Dashboard deployment failed!${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Dashboard deployed successfully${NC}\n"

# Step 4: Summary
echo -e "${BLUE}=========================================="
echo "Deployment Complete!"
echo -e "==========================================${NC}\n"

echo -e "${GREEN}Your PDF Splitter Service is now live!${NC}\n"

echo "Access your dashboard at:"
echo -e "${BLUE}$DASHBOARD_URL${NC}\n"

echo "API Endpoints:"
echo -e "  Upload: ${BLUE}${API_ENDPOINT}/upload${NC}"
echo -e "  Metadata: ${BLUE}${API_ENDPOINT}/metadata${NC}\n"

echo "Next steps:"
echo "  1. Open the dashboard URL in your browser"
echo "  2. Upload a PDF file to test the service"
echo "  3. Monitor CloudWatch logs for any issues"
echo ""
echo "To view logs:"
echo "  aws logs tail /aws/lambda/pdf-splitter-service-upload-${ENVIRONMENT} --follow"
echo "  aws logs tail /aws/lambda/pdf-splitter-service-processing-${ENVIRONMENT} --follow"
echo ""
