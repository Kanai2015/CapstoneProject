# Getting Started with PDF Splitter Service

Welcome! This guide will help you get started based on your goals.

## 🎯 What Do You Want to Do?

### I want to learn and explore the code
→ **Start with Local Development**
- Time: 5 minutes
- Cost: Free
- See: [QUICK_START_LOCAL.md](QUICK_START_LOCAL.md)

### I want to develop new features
→ **Start with Local Development**
- Time: 5 minutes
- Cost: Free
- See: [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)

### I want to test the complete workflow
→ **Use LocalStack**
- Time: 15 minutes
- Cost: Free
- Requires: Docker
- See: [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md) → LocalStack section

### I want to deploy to production
→ **Deploy to AWS**
- Time: 30 minutes
- Cost: ~$5-20/month (Free tier available)
- Requires: AWS Account
- See: [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)

### I'm not sure / I want to see all options
→ **Read the Complete Guide**
- See: [HOW_TO_RUN.md](HOW_TO_RUN.md)
- See: [LOCAL_VS_AWS.md](LOCAL_VS_AWS.md)

---

## 🚀 Fastest Path to Running Code

### Step 1: Run Setup Script (5 minutes)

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
- ✅ Set up Python virtual environments
- ✅ Install all dependencies
- ✅ Run all tests (should see 59 tests pass)

### Step 2: Start the Dashboard

```bash
cd dashboard
npm run dev
```

Open your browser to: **http://localhost:5173**

### Step 3: Explore the Code

**Lambda Functions:**
- `lambda/upload/handler.py` - Handles PDF uploads
- `lambda/processing/handler.py` - Splits PDFs at blank pages

**React Dashboard:**
- `dashboard/src/App.tsx` - Main application
- `dashboard/src/components/FileUpload.tsx` - Upload interface
- `dashboard/src/components/MetadataTable.tsx` - Metadata display

**Tests:**
- `lambda/upload/tests/` - Upload Lambda tests
- `lambda/processing/tests/` - Processing Lambda tests
- `dashboard/src/api/client.test.ts` - Dashboard tests

### Step 4: Run Tests

```bash
# Upload Lambda
cd lambda/upload
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pytest tests/ -v

# Processing Lambda
cd lambda/processing
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pytest tests/ -v

# Dashboard
cd dashboard
npm test
```

**Expected Results:**
- Upload Lambda: 25 tests pass ✅
- Processing Lambda: 26 tests pass ✅
- Dashboard: 8 tests pass ✅

---

## 📚 Documentation Roadmap

### For Beginners
1. **[QUICK_START_LOCAL.md](QUICK_START_LOCAL.md)** - Get running in 5 minutes
2. **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Quick command reference
3. **[.kiro/specs/pdf-splitter-service/requirements.md](.kiro/specs/pdf-splitter-service/requirements.md)** - What the system does

### For Developers
1. **[LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)** - Detailed development guide
2. **[.kiro/specs/pdf-splitter-service/design.md](.kiro/specs/pdf-splitter-service/design.md)** - Architecture and design
3. **[.kiro/specs/pdf-splitter-service/tasks.md](.kiro/specs/pdf-splitter-service/tasks.md)** - Implementation tasks

### For DevOps/Deployment
1. **[LOCAL_VS_AWS.md](LOCAL_VS_AWS.md)** - Compare deployment options
2. **[infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)** - AWS deployment guide
3. **[infrastructure/terraform/README.md](infrastructure/terraform/README.md)** - Terraform details

### Complete Reference
1. **[HOW_TO_RUN.md](HOW_TO_RUN.md)** - Complete guide for all scenarios
2. **[README.md](README.md)** - Project overview and documentation index

---

## 🎓 Learning Path

### Week 1: Local Development
**Goal:** Understand the codebase and run tests

**Day 1-2:**
- Run setup script
- Explore Lambda functions
- Run tests and understand what they validate
- Read requirements document

**Day 3-4:**
- Modify code and see tests fail/pass
- Add new test cases
- Explore React dashboard
- Read design document

**Day 5:**
- Make a small feature change
- Write tests for your change
- Run all tests to ensure nothing breaks

### Week 2: Integration Testing
**Goal:** Test complete workflows with LocalStack

**Day 1-2:**
- Install Docker Desktop
- Set up LocalStack
- Create local AWS resources

**Day 3-4:**
- Test upload workflow
- Test processing workflow
- Test S3 event triggers

**Day 5:**
- Run integration tests
- Debug any issues
- Document your findings

### Week 3: AWS Deployment
**Goal:** Deploy to AWS and validate in production

**Day 1-2:**
- Set up AWS account
- Configure AWS CLI
- Review Terraform configuration

**Day 3-4:**
- Deploy infrastructure with Terraform
- Test API endpoints
- Deploy dashboard

**Day 5:**
- Monitor CloudWatch logs
- Test with real PDFs
- Validate complete workflow

---

## 🔧 Prerequisites

### Required
- **Python 3.11+** - [Download](https://www.python.org/)
- **Node.js 18+** - [Download](https://nodejs.org/)
- **Git** - [Download](https://git-scm.com/)

### Optional (for LocalStack)
- **Docker Desktop** - [Download](https://www.docker.com/products/docker-desktop)

### Optional (for AWS Deployment)
- **AWS Account** - [Sign up](https://aws.amazon.com/)
- **AWS CLI** - [Install](https://aws.amazon.com/cli/)
- **Terraform** - [Install](https://www.terraform.io/downloads)

---

## ✅ Verification Checklist

### After Setup
- [ ] Python 3.11+ installed (`python --version`)
- [ ] Node.js 18+ installed (`node --version`)
- [ ] Setup script completed successfully
- [ ] All 59 tests passing
- [ ] Dashboard running at http://localhost:5173

### After LocalStack Setup
- [ ] Docker Desktop installed and running
- [ ] LocalStack started (`localstack status`)
- [ ] S3 buckets created (`awslocal s3 ls`)
- [ ] DynamoDB table created (`awslocal dynamodb list-tables`)

### After AWS Deployment
- [ ] AWS CLI configured (`aws sts get-caller-identity`)
- [ ] Terraform initialized (`terraform init`)
- [ ] Infrastructure deployed (`terraform apply`)
- [ ] API endpoints accessible (`curl $API_ENDPOINT/metadata`)

---

## 🆘 Troubleshooting

### Setup Script Fails

**Python not found:**
```bash
# Install Python 3.11+ from https://www.python.org/
# Make sure to check "Add Python to PATH" during installation
```

**Node not found:**
```bash
# Install Node.js 18+ from https://nodejs.org/
```

**Tests fail:**
```bash
# Reinstall dependencies
cd lambda/upload
pip install -r requirements.txt
pytest tests/ -v
```

### Dashboard Won't Start

**Port 5173 in use:**
```bash
# Kill other Vite processes or change port in vite.config.ts
```

**Dependencies missing:**
```bash
cd dashboard
npm install
npm run dev
```

### LocalStack Issues

**Docker not running:**
```bash
# Start Docker Desktop
# Wait for it to fully start
# Then: localstack start -d
```

**Resources not found:**
```bash
# Recreate resources
awslocal s3 mb s3://pdf-splitter-uploads-local
awslocal dynamodb create-table ...
```

### AWS Deployment Issues

**Credentials error:**
```bash
# Configure AWS CLI
aws configure
# Enter: Access Key ID, Secret Access Key, Region, Output format
```

**Terraform errors:**
```bash
# Check credentials
aws sts get-caller-identity

# Reinitialize
cd infrastructure/terraform
terraform init
```

---

## 🎯 Next Steps

### You've Completed Setup
1. ✅ Explore the code
2. ✅ Run tests
3. ✅ Read the design document
4. ✅ Try making a small change

### Ready for More?
1. Set up LocalStack for integration testing
2. Deploy to AWS for production
3. Add new features
4. Write more tests

### Want to Contribute?
1. Review the task list: `.kiro/specs/pdf-splitter-service/tasks.md`
2. Pick an optional task (marked with `*`)
3. Implement and test
4. Submit your changes

---

## 📞 Need Help?

### Documentation
- **Quick Start:** [QUICK_START_LOCAL.md](QUICK_START_LOCAL.md)
- **Complete Guide:** [HOW_TO_RUN.md](HOW_TO_RUN.md)
- **Development:** [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)
- **Deployment:** [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)

### Code Examples
- Check test files for usage examples
- Review Lambda handlers for implementation patterns
- Look at React components for UI patterns

### Architecture
- **Requirements:** `.kiro/specs/pdf-splitter-service/requirements.md`
- **Design:** `.kiro/specs/pdf-splitter-service/design.md`
- **Tasks:** `.kiro/specs/pdf-splitter-service/tasks.md`

---

## 🚀 Ready to Start?

Run this command now:

**Windows:**
```bash
setup-dev-environment.bat
```

**Linux/Mac:**
```bash
chmod +x setup-dev-environment.sh
./setup-dev-environment.sh
```

Then:
```bash
cd dashboard
npm run dev
```

**Welcome to the PDF Splitter Service! 🎉**
