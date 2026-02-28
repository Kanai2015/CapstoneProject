# Quick Reference Card

## 🎯 Three Ways to Run

| Method | Time | Cost | Best For |
|--------|------|------|----------|
| **Local Dev** | 5 min | Free | Development & Testing |
| **LocalStack** | 15 min | Free | Integration Testing |
| **AWS** | 30 min | $5-20/mo | Production |

---

## 🚀 Local Development

### Setup (One Time)
```bash
# Windows
setup-dev-environment.bat

# Linux/Mac
./setup-dev-environment.sh
```

### Daily Commands
```bash
# Start dashboard
cd dashboard && npm run dev

# Run tests
cd lambda/upload && pytest tests/ -v
cd lambda/processing && pytest tests/ -v
cd dashboard && npm test

# Activate Python env
cd lambda/upload && venv\Scripts\activate  # Windows
cd lambda/upload && source venv/bin/activate  # Linux/Mac
```

---

## 🐳 LocalStack

### Start
```bash
localstack start -d
```

### Create Resources
```bash
awslocal s3 mb s3://pdf-splitter-uploads-local
awslocal s3 mb s3://pdf-splitter-outputs-local
awslocal dynamodb create-table \
    --table-name pdf-metadata-local \
    --attribute-definitions AttributeName=processing_id,AttributeType=S \
    --key-schema AttributeName=processing_id,KeyType=HASH \
    --billing-mode PAY_PER_REQUEST
```

### Stop
```bash
localstack stop
```

---

## ☁️ AWS Deployment

### Deploy
```bash
cd infrastructure/terraform
terraform init
terraform apply -var-file="environments/dev.tfvars"
```

### Get Endpoints
```bash
terraform output api_endpoint
```

### Test
```bash
API_ENDPOINT=$(terraform output -raw api_endpoint)
curl -X POST $API_ENDPOINT/upload -F "file=@test.pdf"
curl $API_ENDPOINT/metadata
```

### Destroy
```bash
# Empty buckets first
aws s3 rm s3://$(terraform output -raw uploads_bucket_name) --recursive
aws s3 rm s3://$(terraform output -raw outputs_bucket_name) --recursive

# Destroy infrastructure
terraform destroy -var-file="environments/dev.tfvars"
```

---

## 📁 Project Structure

```
pdf-splitter-service/
├── lambda/
│   ├── upload/          # Upload Lambda (validation, S3)
│   └── processing/      # Processing Lambda (splitting)
├── dashboard/           # React UI
├── infrastructure/      # Terraform configs
│   └── terraform/
│       └── modules/     # Reusable modules
└── .kiro/specs/         # Requirements & design
```

---

## 🧪 Test Results

All tests should pass:
- Upload Lambda: **25 tests**
- Processing Lambda: **26 tests**
- Dashboard: **8 tests**
- **Total: 59 tests**

---

## 🔗 Key Files

### Lambda Functions
- `lambda/upload/handler.py` - Upload handler
- `lambda/processing/handler.py` - Processing handler

### React Dashboard
- `dashboard/src/App.tsx` - Main app
- `dashboard/src/components/FileUpload.tsx` - Upload UI
- `dashboard/src/components/MetadataTable.tsx` - Metadata display

### Infrastructure
- `infrastructure/terraform/main.tf` - Main config
- `infrastructure/terraform/modules/` - Modules

### Documentation
- `HOW_TO_RUN.md` - Complete guide
- `QUICK_START_LOCAL.md` - Quick local setup
- `LOCAL_DEVELOPMENT.md` - Detailed local guide
- `infrastructure/DEPLOYMENT.md` - AWS deployment

---

## 🆘 Common Issues

### Module not found
```bash
cd lambda/upload
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

### Port in use
```bash
# Change port in dashboard/vite.config.ts
# Or kill process using port 5173
```

### Docker not running
```bash
# Start Docker Desktop
```

### AWS credentials
```bash
aws configure
# Enter: Access Key, Secret Key, Region, Output format
```

---

## 📊 AWS Costs (Estimated)

### Free Tier (First 12 Months)
- Lambda: 1M requests/month
- S3: 5GB storage
- DynamoDB: 25GB storage
- API Gateway: 1M requests/month

### After Free Tier (Low Usage)
- API Gateway: $3.50/month
- Lambda: $0.20/month
- S3: $0.50/month
- DynamoDB: $1.25/month
- CloudWatch: $0.50/month
- **Total: ~$6/month**

---

## 🎓 Learning Path

1. **Day 1:** Run locally, explore code
2. **Day 2:** Understand architecture, run tests
3. **Day 3:** Try LocalStack
4. **Day 4:** Deploy to AWS

---

## ✅ Success Checklist

### Local Development
- [ ] Setup script completed
- [ ] All 59 tests passing
- [ ] Dashboard running at http://localhost:5173

### LocalStack
- [ ] Docker running
- [ ] LocalStack started
- [ ] Resources created

### AWS
- [ ] Infrastructure deployed
- [ ] API endpoints working
- [ ] Dashboard deployed

---

## 🔍 Monitoring (AWS)

### CloudWatch Logs
- `/aws/lambda/pdf-splitter-service-upload-dev`
- `/aws/lambda/pdf-splitter-service-processing-dev`

### AWS Console
- **S3:** View uploaded/split PDFs
- **DynamoDB:** View metadata records
- **Lambda:** View function metrics
- **API Gateway:** View API metrics

---

## 📞 Need Help?

1. Check [HOW_TO_RUN.md](HOW_TO_RUN.md)
2. Review [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)
3. Check [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)
4. Review code comments
5. Check test files for examples

---

## 🚀 Quick Start Command

```bash
# Just run this!
setup-dev-environment.bat  # Windows
./setup-dev-environment.sh # Linux/Mac
```

Then:
```bash
cd dashboard && npm run dev
```

**That's it! You're running locally.**

---

## 📚 Full Documentation

See [README.md](README.md) for complete documentation index.
