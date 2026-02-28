# How to Run the PDF Splitter Service

This is your complete guide to running the PDF Splitter Service locally or deploying to AWS.

## 🎯 Choose Your Path

### Path 1: Local Development (Fastest - 5 minutes)
**Best for:** Learning, development, testing
**Requirements:** Python 3.11+, Node.js 18+
**Cost:** Free
**See:** [QUICK_START_LOCAL.md](QUICK_START_LOCAL.md)

### Path 2: LocalStack (Full Simulation - 15 minutes)
**Best for:** Integration testing, pre-deployment validation
**Requirements:** Docker, Python, Node.js
**Cost:** Free
**See:** [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md) → LocalStack section

### Path 3: AWS Deployment (Production - 30 minutes)
**Best for:** Production use, demonstrations
**Requirements:** AWS Account, Terraform, AWS CLI
**Cost:** ~$5-20/month (Free tier available)
**See:** [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)

---

## 🚀 Path 1: Local Development (Recommended Start)

### One-Command Setup

**Windows:**
```bash
setup-dev-environment.bat
```

**Linux/Mac:**
```bash
chmod +x setup-dev-environment.sh
./setup-dev-environment.sh
```

This will:
1. ✅ Set up Upload Lambda with dependencies
2. ✅ Set up Processing Lambda with dependencies
3. ✅ Install React Dashboard dependencies
4. ✅ Run all tests to verify everything works

### Start the Dashboard

```bash
cd dashboard
npm run dev
```

Open your browser to: **http://localhost:5173**

### What You Can Do

- ✅ Develop and test Lambda functions
- ✅ Run unit tests (pytest)
- ✅ Develop React dashboard UI
- ✅ Test PDF validation logic
- ✅ Test blank page detection
- ✅ Test PDF splitting logic
- ⚠️ Cannot upload to real S3 (uses mocks)
- ⚠️ Cannot store in real DynamoDB (uses mocks)

### Run Tests

```bash
# Upload Lambda tests
cd lambda/upload
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pytest tests/ -v

# Processing Lambda tests
cd lambda/processing
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pytest tests/ -v

# Dashboard tests
cd dashboard
npm test
```

### Test Results (All Should Pass)
- Upload Lambda: 25 tests
- Processing Lambda: 26 tests
- Dashboard: 8 tests

---

## 🐳 Path 2: LocalStack (Full AWS Simulation)

### Prerequisites

1. Install Docker Desktop
2. Install LocalStack:
   ```bash
   pip install localstack awscli-local
   ```

### Start LocalStack

```bash
# Start LocalStack
localstack start -d

# Or use Docker Compose
docker-compose up -d
```

### Create AWS Resources Locally

```bash
# Create S3 buckets
awslocal s3 mb s3://pdf-splitter-uploads-local
awslocal s3 mb s3://pdf-splitter-outputs-local

# Create DynamoDB table
awslocal dynamodb create-table \
    --table-name pdf-metadata-local \
    --attribute-definitions AttributeName=processing_id,AttributeType=S \
    --key-schema AttributeName=processing_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST
```

### Configure Environment

Create `.env` files in Lambda directories:

**lambda/upload/.env:**
```bash
AWS_ENDPOINT_URL=http://localhost:4566
UPLOADS_BUCKET=pdf-splitter-uploads-local
METADATA_TABLE=pdf-metadata-local
AWS_REGION=us-east-1
```

**lambda/processing/.env:**
```bash
AWS_ENDPOINT_URL=http://localhost:4566
UPLOADS_BUCKET=pdf-splitter-uploads-local
OUTPUTS_BUCKET=pdf-splitter-outputs-local
METADATA_TABLE=pdf-metadata-local
AWS_REGION=us-east-1
```

### Test with LocalStack

```python
# test_local.py
import json
from handler import upload_handler

# Create test event
event = {
    'httpMethod': 'POST',
    'path': '/upload',
    'body': '...'  # Your PDF data
}

# Test
response = upload_handler(event, {})
print(json.dumps(response, indent=2))
```

### What You Can Do

- ✅ Test complete upload workflow
- ✅ Test S3 event triggers
- ✅ Test DynamoDB operations
- ✅ Test API Gateway integration
- ✅ Validate before AWS deployment
- ⚠️ Requires Docker running
- ⚠️ More complex setup

---

## ☁️ Path 3: AWS Deployment (Production)

### Prerequisites

1. AWS Account
2. AWS CLI configured (`aws configure`)
3. Terraform installed
4. Python 3.11+ and Node.js 18+

### Deploy Infrastructure

```bash
# Navigate to Terraform directory
cd infrastructure/terraform

# Initialize Terraform
terraform init

# Review what will be created
terraform plan -var-file="environments/dev.tfvars"

# Deploy
terraform apply -var-file="environments/dev.tfvars"
```

### Get API Endpoints

```bash
# Get all outputs
terraform output

# Get specific endpoint
terraform output api_endpoint
```

### Deploy Dashboard

```bash
# Build dashboard
cd dashboard
npm run build

# Update API endpoint in dashboard config
# Then upload to S3 or your hosting service
```

### Test Deployment

```bash
# Get API endpoint
API_ENDPOINT=$(cd infrastructure/terraform && terraform output -raw api_endpoint)

# Test upload
curl -X POST $API_ENDPOINT/upload -F "file=@test.pdf"

# Test metadata
curl $API_ENDPOINT/metadata
```

### What You Get

- ✅ Production-ready serverless application
- ✅ Auto-scaling Lambda functions
- ✅ Real S3 storage
- ✅ Real DynamoDB database
- ✅ API Gateway endpoints
- ✅ CloudWatch monitoring
- ⚠️ AWS costs apply (~$5-20/month)
- ⚠️ Requires AWS account

### Monitor

- **CloudWatch Logs:**
  - `/aws/lambda/pdf-splitter-service-upload-dev`
  - `/aws/lambda/pdf-splitter-service-processing-dev`
- **CloudWatch Metrics:** Lambda invocations, errors, duration
- **S3 Console:** View uploaded and split PDFs
- **DynamoDB Console:** View metadata records

### Clean Up (Delete Everything)

```bash
cd infrastructure/terraform

# Empty S3 buckets first
UPLOADS_BUCKET=$(terraform output -raw uploads_bucket_name)
OUTPUTS_BUCKET=$(terraform output -raw outputs_bucket_name)
aws s3 rm s3://$UPLOADS_BUCKET --recursive
aws s3 rm s3://$OUTPUTS_BUCKET --recursive

# Destroy infrastructure
terraform destroy -var-file="environments/dev.tfvars"
```

---

## 📊 Comparison Table

| Feature | Local Dev | LocalStack | AWS |
|---------|-----------|------------|-----|
| Setup Time | 5 min | 15 min | 30 min |
| Cost | Free | Free | $5-20/mo |
| Internet | No | No | Yes |
| AWS Account | No | No | Yes |
| Docker | No | Yes | No |
| Real AWS | No | Simulated | Yes |
| Best For | Development | Testing | Production |

---

## 🎓 Learning Path

### Day 1: Get Started Locally
1. Run `setup-dev-environment.bat` (or .sh)
2. Explore the code in `lambda/` directories
3. Run tests: `pytest tests/ -v`
4. Start dashboard: `cd dashboard && npm run dev`
5. Read the design doc: `.kiro/specs/pdf-splitter-service/design.md`

### Day 2: Understand the Architecture
1. Read [LOCAL_VS_AWS.md](LOCAL_VS_AWS.md)
2. Review Lambda handlers: `lambda/upload/handler.py`
3. Review React components: `dashboard/src/components/`
4. Run tests and understand what they validate

### Day 3: Try LocalStack
1. Install Docker Desktop
2. Follow LocalStack setup in [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)
3. Test complete workflows
4. Understand S3 event triggers

### Day 4: Deploy to AWS
1. Set up AWS account (free tier)
2. Configure AWS CLI
3. Follow [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)
4. Deploy and test in AWS

---

## 🆘 Troubleshooting

### "Python not found"
**Solution:** Install Python 3.11+ from https://www.python.org/

### "Node not found"
**Solution:** Install Node.js 18+ from https://nodejs.org/

### "Module not found" in Python
**Solution:** Activate virtual environment:
```bash
cd lambda/upload
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### Tests failing
**Solution:** Reinstall dependencies:
```bash
pip install -r requirements.txt
```

### Port 5173 already in use
**Solution:** Kill other Vite processes or change port in `vite.config.ts`

### Docker not running (LocalStack)
**Solution:** Start Docker Desktop

### AWS credentials error
**Solution:** Run `aws configure` and enter your credentials

### Terraform errors
**Solution:** Check AWS credentials with `aws sts get-caller-identity`

---

## 📚 Additional Resources

### Documentation
- [QUICK_START_LOCAL.md](QUICK_START_LOCAL.md) - Quick local setup
- [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md) - Detailed local guide
- [LOCAL_VS_AWS.md](LOCAL_VS_AWS.md) - Compare options
- [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md) - AWS deployment

### Specifications
- [Requirements](.kiro/specs/pdf-splitter-service/requirements.md)
- [Design](.kiro/specs/pdf-splitter-service/design.md)
- [Tasks](.kiro/specs/pdf-splitter-service/tasks.md)

### Code Structure
- `lambda/upload/handler.py` - Upload Lambda
- `lambda/processing/handler.py` - Processing Lambda
- `dashboard/src/App.tsx` - React dashboard
- `infrastructure/terraform/` - Infrastructure as code

---

## 🎯 Quick Commands Reference

### Local Development
```bash
# Setup everything
setup-dev-environment.bat  # Windows
./setup-dev-environment.sh # Linux/Mac

# Run tests
cd lambda/upload && pytest tests/ -v
cd lambda/processing && pytest tests/ -v
cd dashboard && npm test

# Start dashboard
cd dashboard && npm run dev
```

### LocalStack
```bash
# Start
localstack start -d

# Create resources
awslocal s3 mb s3://pdf-splitter-uploads-local
awslocal dynamodb create-table ...

# Stop
localstack stop
```

### AWS Deployment
```bash
# Deploy
cd infrastructure/terraform
terraform init
terraform apply -var-file="environments/dev.tfvars"

# Get endpoints
terraform output

# Destroy
terraform destroy -var-file="environments/dev.tfvars"
```

---

## ✅ Success Checklist

### Local Development
- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] Setup script completed successfully
- [ ] All tests passing (25 + 26 + 8 = 59 tests)
- [ ] Dashboard running at http://localhost:5173

### LocalStack
- [ ] Docker Desktop installed and running
- [ ] LocalStack started
- [ ] S3 buckets created
- [ ] DynamoDB table created
- [ ] Environment variables configured

### AWS Deployment
- [ ] AWS account created
- [ ] AWS CLI configured
- [ ] Terraform installed
- [ ] Infrastructure deployed
- [ ] API endpoints accessible
- [ ] Dashboard deployed

---

## 🚀 Next Steps

1. **Start with local development** - Run the setup script
2. **Explore the code** - Understand how it works
3. **Run the tests** - See what's validated
4. **Try LocalStack** - Test complete workflows
5. **Deploy to AWS** - Go to production

**Need help?** Check the documentation links above or review the code comments.

**Ready to start?** Run `setup-dev-environment.bat` (Windows) or `./setup-dev-environment.sh` (Linux/Mac)!
