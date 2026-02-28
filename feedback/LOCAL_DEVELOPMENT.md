# Local Development Guide

This guide explains how to run and test the PDF Splitter Service locally for development purposes.

## Overview

The PDF Splitter Service is designed as a serverless AWS application. For local development, you have two options:

1. **Unit Testing** - Test individual components without AWS services
2. **Local AWS Simulation** - Use LocalStack or AWS SAM to simulate AWS services locally

## Option 1: Unit Testing (Recommended for Development)

This approach uses mocked AWS services and is the fastest way to develop and test.

### Prerequisites

- Python 3.11+
- Node.js 18+
- pip (Python package manager)
- npm (Node package manager)

### Setup Steps

#### 1. Set Up Upload Lambda

```bash
cd lambda/upload

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v
```

#### 2. Set Up Processing Lambda

```bash
cd lambda/processing

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v
```

#### 3. Set Up React Dashboard

```bash
cd dashboard

# Install dependencies
npm install

# Run development server
npm run dev

# The dashboard will be available at http://localhost:5173
```

#### 4. Run Tests

```bash
# Upload Lambda tests
cd lambda/upload
pytest tests/ -v

# Processing Lambda tests
cd lambda/processing
pytest tests/ -v

# Dashboard tests
cd dashboard
npm test
```

## Option 2: Local AWS Simulation with LocalStack

LocalStack provides a local AWS cloud stack for development and testing.

### Prerequisites

- Docker Desktop installed and running
- Python 3.11+
- Node.js 18+
- AWS CLI installed

### Setup Steps

#### 1. Install LocalStack

```bash
pip install localstack awscli-local
```

#### 2. Start LocalStack

```bash
# Start LocalStack with required services
localstack start -d

# Or use Docker Compose (create docker-compose.yml first)
docker-compose up -d
```

#### 3. Create docker-compose.yml

```yaml
version: '3.8'

services:
  localstack:
    image: localstack/localstack:latest
    ports:
      - "4566:4566"
      - "4571:4571"
    environment:
      - SERVICES=s3,dynamodb,lambda,apigateway,iam,cloudwatch
      - DEBUG=1
      - DATA_DIR=/tmp/localstack/data
      - LAMBDA_EXECUTOR=docker
      - DOCKER_HOST=unix:///var/run/docker.sock
    volumes:
      - "./localstack-data:/tmp/localstack"
      - "/var/run/docker.sock:/var/run/docker.sock"
```

#### 4. Set Up Local AWS Resources

```bash
# Set endpoint for LocalStack
export AWS_ENDPOINT_URL=http://localhost:4566

# Create S3 buckets
awslocal s3 mb s3://pdf-splitter-uploads-local
awslocal s3 mb s3://pdf-splitter-outputs-local

# Create DynamoDB table
awslocal dynamodb create-table \
    --table-name pdf-metadata-local \
    --attribute-definitions AttributeName=processing_id,AttributeType=S \
    --key-schema AttributeName=processing_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST

# Verify resources
awslocal s3 ls
awslocal dynamodb list-tables
```

#### 5. Configure Environment Variables

Create `.env` files for each Lambda function:

**lambda/upload/.env**
```bash
AWS_ENDPOINT_URL=http://localhost:4566
UPLOADS_BUCKET=pdf-splitter-uploads-local
METADATA_TABLE=pdf-metadata-local
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
```

**lambda/processing/.env**
```bash
AWS_ENDPOINT_URL=http://localhost:4566
UPLOADS_BUCKET=pdf-splitter-uploads-local
OUTPUTS_BUCKET=pdf-splitter-outputs-local
METADATA_TABLE=pdf-metadata-local
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
```

#### 6. Run Lambda Functions Locally

You can test Lambda functions directly with Python:

```python
# test_local.py
import json
import base64
from handler import upload_handler

# Create a test event
with open('test.pdf', 'rb') as f:
    pdf_content = f.read()

# Simulate API Gateway event
event = {
    'httpMethod': 'POST',
    'path': '/upload',
    'headers': {
        'content-type': 'multipart/form-data; boundary=----WebKitFormBoundary'
    },
    'body': base64.b64encode(pdf_content).decode('utf-8'),
    'isBase64Encoded': True
}

# Invoke handler
response = upload_handler(event, {})
print(json.dumps(response, indent=2))
```

## Option 3: AWS SAM Local

AWS SAM (Serverless Application Model) provides local Lambda execution.

### Prerequisites

- AWS SAM CLI installed
- Docker Desktop running

### Setup Steps

#### 1. Install AWS SAM CLI

```bash
# Windows (using Chocolatey)
choco install aws-sam-cli

# Mac (using Homebrew)
brew install aws-sam-cli

# Or download from: https://aws.amazon.com/serverless/sam/
```

#### 2. Create SAM Template

Create `template.yaml` in the project root:

```yaml
AWSTemplateFormatVersion: '2010-09-09'
Transform: AWS::Serverless-2016-10-31

Globals:
  Function:
    Timeout: 30
    Runtime: python3.11

Resources:
  UploadFunction:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: lambda/upload/
      Handler: handler.upload_handler
      Environment:
        Variables:
          UPLOADS_BUCKET: pdf-splitter-uploads-local
          METADATA_TABLE: pdf-metadata-local
      Events:
        Upload:
          Type: Api
          Properties:
            Path: /upload
            Method: post
        Metadata:
          Type: Api
          Properties:
            Path: /metadata
            Method: get

  ProcessingFunction:
    Type: AWS::Serverless::Function
    Properties:
      CodeUri: lambda/processing/
      Handler: handler.processing_handler
      Environment:
        Variables:
          UPLOADS_BUCKET: pdf-splitter-uploads-local
          OUTPUTS_BUCKET: pdf-splitter-outputs-local
          METADATA_TABLE: pdf-metadata-local
```

#### 3. Start Local API

```bash
# Start local API Gateway and Lambda
sam local start-api --port 3000

# The API will be available at http://localhost:3000
```

#### 4. Test Endpoints

```bash
# Test upload endpoint
curl -X POST http://localhost:3000/upload \
  -F "file=@test.pdf"

# Test metadata endpoint
curl http://localhost:3000/metadata
```

## Development Workflow

### 1. Make Code Changes

Edit Lambda functions or React components as needed.

### 2. Run Unit Tests

```bash
# Test Lambda functions
cd lambda/upload && pytest tests/ -v
cd lambda/processing && pytest tests/ -v

# Test dashboard
cd dashboard && npm test
```

### 3. Manual Testing

For manual testing, you can:

1. **Test Lambda functions directly:**
   ```python
   # In Python REPL
   from handler import upload_handler, validate_pdf
   
   # Test validation
   with open('test.pdf', 'rb') as f:
       result = validate_pdf(f.read())
   print(result)
   ```

2. **Test dashboard with mock API:**
   - Update `dashboard/src/api/client.ts` to use mock data
   - Run `npm run dev` and test in browser

### 4. Integration Testing

Use the test scripts to verify end-to-end flows:

```bash
# Run all tests
cd lambda/upload && pytest tests/ -v
cd lambda/processing && pytest tests/ -v
cd dashboard && npm test
```

## Debugging

### Python Lambda Functions

Use Python debugger:

```python
# Add to your code
import pdb; pdb.set_trace()

# Or use VS Code debugger with launch.json
```

### React Dashboard

Use browser DevTools:
- Open Chrome/Edge DevTools (F12)
- Use React DevTools extension
- Check Console for errors
- Use Network tab to inspect API calls

### VS Code Launch Configuration

Create `.vscode/launch.json`:

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "Python: Upload Lambda",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/lambda/upload/handler.py",
      "console": "integratedTerminal",
      "env": {
        "UPLOADS_BUCKET": "pdf-splitter-uploads-local",
        "METADATA_TABLE": "pdf-metadata-local"
      }
    },
    {
      "name": "Python: Processing Lambda",
      "type": "python",
      "request": "launch",
      "program": "${workspaceFolder}/lambda/processing/handler.py",
      "console": "integratedTerminal",
      "env": {
        "UPLOADS_BUCKET": "pdf-splitter-uploads-local",
        "OUTPUTS_BUCKET": "pdf-splitter-outputs-local",
        "METADATA_TABLE": "pdf-metadata-local"
      }
    }
  ]
}
```

## Quick Start Script

Create a quick start script for easy setup:

**setup-local.bat** (Windows):
```batch
@echo off
echo Setting up PDF Splitter Service for local development...

echo.
echo [1/4] Setting up Upload Lambda...
cd lambda\upload
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
pytest tests\ -v
cd ..\..

echo.
echo [2/4] Setting up Processing Lambda...
cd lambda\processing
python -m venv venv
call venv\Scripts\activate
pip install -r requirements.txt
pytest tests\ -v
cd ..\..

echo.
echo [3/4] Setting up Dashboard...
cd dashboard
call npm install
call npm test
cd ..

echo.
echo [4/4] Setup complete!
echo.
echo To run the dashboard: cd dashboard && npm run dev
echo To run tests: pytest tests/ -v (in lambda directories)
```

**setup-local.sh** (Linux/Mac):
```bash
#!/bin/bash
echo "Setting up PDF Splitter Service for local development..."

echo ""
echo "[1/4] Setting up Upload Lambda..."
cd lambda/upload
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest tests/ -v
cd ../..

echo ""
echo "[2/4] Setting up Processing Lambda..."
cd lambda/processing
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest tests/ -v
cd ../..

echo ""
echo "[3/4] Setting up Dashboard..."
cd dashboard
npm install
npm test
cd ..

echo ""
echo "[4/4] Setup complete!"
echo ""
echo "To run the dashboard: cd dashboard && npm run dev"
echo "To run tests: pytest tests/ -v (in lambda directories)"
```

## Common Issues

### Issue: Module not found errors
**Solution:** Ensure virtual environment is activated and dependencies are installed

### Issue: AWS credentials error
**Solution:** Set dummy credentials for LocalStack:
```bash
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
```

### Issue: Port already in use
**Solution:** Change port in `npm run dev` or SAM local start-api

### Issue: Docker not running (for LocalStack/SAM)
**Solution:** Start Docker Desktop before running LocalStack or SAM

## Next Steps

Once local development is complete:

1. Run all tests to ensure everything works
2. Deploy to AWS using Terraform (see `infrastructure/DEPLOYMENT.md`)
3. Update dashboard API endpoint to point to AWS API Gateway
4. Test in AWS environment

## Resources

- [LocalStack Documentation](https://docs.localstack.cloud/)
- [AWS SAM Documentation](https://docs.aws.amazon.com/serverless-application-model/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Vite Documentation](https://vitejs.dev/)
