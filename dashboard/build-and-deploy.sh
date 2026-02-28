#!/bin/bash
# Dashboard Build and Deploy Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}PDF Splitter Dashboard - Build and Deploy${NC}"
echo "=========================================="

# Check if API endpoint is provided
if [ -z "$1" ]; then
    echo -e "${RED}Error: API endpoint is required${NC}"
    echo "Usage: ./build-and-deploy.sh <API_ENDPOINT> [S3_BUCKET] [CLOUDFRONT_DISTRIBUTION_ID]"
    echo "Example: ./build-and-deploy.sh https://abc123.execute-api.us-east-1.amazonaws.com/prod pdf-splitter-service-dev-dashboard d1234567890abc"
    exit 1
fi

API_ENDPOINT=$1
S3_BUCKET=$2
CLOUDFRONT_DISTRIBUTION_ID=$3

# Step 1: Build the dashboard with API endpoint
echo -e "\n${YELLOW}Step 1: Building dashboard...${NC}"
export VITE_API_ENDPOINT=$API_ENDPOINT
npm run build

if [ $? -ne 0 ]; then
    echo -e "${RED}Build failed!${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Build completed successfully${NC}"

# Step 2: Upload to S3 (if bucket provided)
if [ -n "$S3_BUCKET" ]; then
    echo -e "\n${YELLOW}Step 2: Uploading to S3...${NC}"
    aws s3 sync dist/ s3://$S3_BUCKET/ --delete
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}S3 upload failed!${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✓ Uploaded to S3: s3://$S3_BUCKET/${NC}"
else
    echo -e "\n${YELLOW}Step 2: Skipping S3 upload (no bucket specified)${NC}"
fi

# Step 3: Invalidate CloudFront cache (if distribution ID provided)
if [ -n "$CLOUDFRONT_DISTRIBUTION_ID" ]; then
    echo -e "\n${YELLOW}Step 3: Invalidating CloudFront cache...${NC}"
    aws cloudfront create-invalidation --distribution-id $CLOUDFRONT_DISTRIBUTION_ID --paths "/*"
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}CloudFront invalidation failed!${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✓ CloudFront cache invalidated${NC}"
else
    echo -e "\n${YELLOW}Step 3: Skipping CloudFront invalidation (no distribution ID specified)${NC}"
fi

echo -e "\n${GREEN}=========================================="
echo -e "Deployment completed successfully!${NC}"
echo -e "API Endpoint: ${YELLOW}$API_ENDPOINT${NC}"
if [ -n "$S3_BUCKET" ]; then
    echo -e "S3 Bucket: ${YELLOW}$S3_BUCKET${NC}"
fi
if [ -n "$CLOUDFRONT_DISTRIBUTION_ID" ]; then
    echo -e "CloudFront Distribution: ${YELLOW}$CLOUDFRONT_DISTRIBUTION_ID${NC}"
fi
