# Local Development vs AWS Deployment

This guide explains the differences between running the PDF Splitter Service locally versus deploying to AWS.

## Architecture Comparison

### Local Development (Unit Testing)

```
┌─────────────────────────────────────────────────────────┐
│                  Your Computer                          │
│                                                         │
│  ┌──────────────┐      ┌──────────────┐               │
│  │   Browser    │      │   Terminal   │               │
│  │              │      │              │               │
│  │  Dashboard   │      │  Run Tests   │               │
│  │  (React)     │      │  pytest      │               │
│  └──────┬───────┘      └──────┬───────┘               │
│         │                     │                        │
│         │                     │                        │
│  ┌──────▼──────────────────────▼───────┐              │
│  │                                      │              │
│  │      Mocked AWS Services             │              │
│  │      (moto library)                  │              │
│  │                                      │              │
│  │  • Mock S3 Buckets                   │              │
│  │  • Mock DynamoDB Tables              │              │
│  │  • Direct Python Function Calls      │              │
│  │                                      │              │
│  └──────────────────────────────────────┘              │
│                                                         │
└─────────────────────────────────────────────────────────┘

✅ Fast iteration
✅ No AWS costs
✅ Works offline
⚠️  Limited to unit tests
⚠️  No real S3/DynamoDB
```

### Local Development (LocalStack)

```
┌─────────────────────────────────────────────────────────┐
│                  Your Computer                          │
│                                                         │
│  ┌──────────────┐                                       │
│  │   Browser    │                                       │
│  │              │                                       │
│  │  Dashboard   │                                       │
│  │  (React)     │                                       │
│  └──────┬───────┘                                       │
│         │                                               │
│         │ HTTP                                          │
│         ▼                                               │
│  ┌─────────────────────────────────────────┐           │
│  │         LocalStack (Docker)             │           │
│  │                                         │           │
│  │  ┌──────────────┐  ┌──────────────┐   │           │
│  │  │ API Gateway  │  │   Lambda     │   │           │
│  │  └──────┬───────┘  └──────┬───────┘   │           │
│  │         │                 │            │           │
│  │  ┌──────▼─────────────────▼───────┐   │           │
│  │  │                                 │   │           │
│  │  │  S3 + DynamoDB (Simulated)      │   │           │
│  │  │                                 │   │           │
│  │  └─────────────────────────────────┘   │           │
│  │                                         │           │
│  └─────────────────────────────────────────┘           │
│                                                         │
└─────────────────────────────────────────────────────────┘

✅ Full AWS simulation
✅ Test complete workflows
✅ No AWS costs
⚠️  Requires Docker
⚠️  More complex setup
```

### AWS Deployment (Production)

```
┌─────────────────────────────────────────────────────────┐
│                    Internet                             │
│                                                         │
│  ┌──────────────┐                                       │
│  │   Browser    │                                       │
│  │              │                                       │
│  │  Dashboard   │                                       │
│  │  (S3 Static) │                                       │
│  └──────┬───────┘                                       │
│         │                                               │
│         │ HTTPS                                         │
│         ▼                                               │
│  ┌─────────────────────────────────────────────────┐   │
│  │              AWS Cloud                          │   │
│  │                                                 │   │
│  │  ┌──────────────┐                               │   │
│  │  │ API Gateway  │                               │   │
│  │  └──────┬───────┘                               │   │
│  │         │                                       │   │
│  │         ▼                                       │   │
│  │  ┌──────────────┐      ┌──────────────┐        │   │
│  │  │   Upload     │      │  Processing  │        │   │
│  │  │   Lambda     │      │   Lambda     │        │   │
│  │  └──────┬───────┘      └──────┬───────┘        │   │
│  │         │                     │                │   │
│  │         ▼                     ▼                │   │
│  │  ┌──────────────┐      ┌──────────────┐        │   │
│  │  │  S3 Uploads  │      │  S3 Outputs  │        │   │
│  │  └──────────────┘      └──────────────┘        │   │
│  │                                                 │   │
│  │  ┌──────────────────────────────────┐          │   │
│  │  │        DynamoDB Table            │          │   │
│  │  └──────────────────────────────────┘          │   │
│  │                                                 │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
└─────────────────────────────────────────────────────────┘

✅ Production-ready
✅ Auto-scaling
✅ Real AWS services
⚠️  AWS costs apply
⚠️  Requires AWS account
```

## Feature Comparison

| Feature | Local (Unit Tests) | Local (LocalStack) | AWS Deployment |
|---------|-------------------|-------------------|----------------|
| **Setup Time** | 5 minutes | 15 minutes | 30 minutes |
| **Cost** | Free | Free | ~$5-20/month |
| **Internet Required** | No | No | Yes |
| **AWS Account** | No | No | Yes |
| **Docker Required** | No | Yes | No |
| **Test Speed** | Very Fast | Fast | Slower |
| **Real AWS Services** | No | Simulated | Yes |
| **S3 Storage** | Mocked | Simulated | Real |
| **DynamoDB** | Mocked | Simulated | Real |
| **Lambda Functions** | Direct calls | Containerized | Serverless |
| **API Gateway** | No | Simulated | Real |
| **CloudWatch Logs** | No | Simulated | Real |
| **Production Ready** | No | No | Yes |
| **Best For** | Development | Integration Testing | Production |

## When to Use Each Approach

### Use Local Unit Testing When:
- ✅ Developing new features
- ✅ Writing and debugging code
- ✅ Running quick tests
- ✅ Working offline
- ✅ Learning the codebase

### Use LocalStack When:
- ✅ Testing complete workflows
- ✅ Verifying S3 event triggers
- ✅ Testing API Gateway integration
- ✅ Debugging Lambda interactions
- ✅ Pre-deployment validation

### Use AWS Deployment When:
- ✅ Production deployment
- ✅ Performance testing at scale
- ✅ Testing with real AWS services
- ✅ Demonstrating to stakeholders
- ✅ End-to-end validation

## Development Workflow

### Recommended Workflow

```
1. Local Unit Testing (Daily Development)
   ├─ Write code
   ├─ Run unit tests (pytest)
   ├─ Fix bugs
   └─ Iterate quickly

2. LocalStack Testing (Before Deployment)
   ├─ Test complete workflows
   ├─ Verify integrations
   └─ Validate S3 triggers

3. AWS Deployment (Staging/Production)
   ├─ Deploy with Terraform
   ├─ Run integration tests
   ├─ Monitor CloudWatch
   └─ Validate in production
```

## Cost Comparison

### Local Development
- **Cost:** $0
- **Time:** Unlimited
- **Resources:** Your computer only

### LocalStack
- **Cost:** $0 (open source)
- **Time:** Unlimited
- **Resources:** Your computer + Docker

### AWS Deployment

**Estimated Monthly Costs (Low Usage):**
- API Gateway: $3.50 (1M requests)
- Lambda: $0.20 (100K invocations)
- S3: $0.50 (10GB storage)
- DynamoDB: $1.25 (on-demand)
- CloudWatch: $0.50 (logs)
- **Total: ~$6/month**

**Estimated Monthly Costs (Medium Usage):**
- API Gateway: $35 (10M requests)
- Lambda: $2 (1M invocations)
- S3: $5 (100GB storage)
- DynamoDB: $12.50 (on-demand)
- CloudWatch: $5 (logs)
- **Total: ~$60/month**

**Free Tier (First 12 Months):**
- Lambda: 1M requests/month free
- S3: 5GB storage free
- DynamoDB: 25GB storage free
- API Gateway: 1M requests/month free

## Quick Start Commands

### Local Unit Testing
```bash
# Setup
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
# Start LocalStack
docker-compose up -d

# Create resources
awslocal s3 mb s3://pdf-splitter-uploads-local
awslocal dynamodb create-table --table-name pdf-metadata-local ...

# Test
python test_local.py
```

### AWS Deployment
```bash
# Deploy
cd infrastructure/terraform
terraform init
terraform apply -var-file="environments/dev.tfvars"

# Get endpoints
terraform output api_endpoint

# Test
curl -X POST $API_ENDPOINT/upload -F "file=@test.pdf"
```

## Troubleshooting

### Local Development Issues
- **Module not found:** Activate virtual environment
- **Tests failing:** Reinstall dependencies
- **Port in use:** Change port in vite.config.ts

### LocalStack Issues
- **Docker not running:** Start Docker Desktop
- **Connection refused:** Check LocalStack is running
- **Resources not found:** Recreate LocalStack resources

### AWS Deployment Issues
- **Terraform errors:** Check AWS credentials
- **Lambda timeout:** Increase timeout in Terraform
- **S3 access denied:** Check IAM permissions
- **API Gateway 502:** Check Lambda logs in CloudWatch

## Next Steps

1. **Start with local unit testing** - See [QUICK_START_LOCAL.md](QUICK_START_LOCAL.md)
2. **Try LocalStack for integration testing** - See [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)
3. **Deploy to AWS when ready** - See [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)

## Resources

- [LocalStack Documentation](https://docs.localstack.cloud/)
- [AWS Lambda Pricing](https://aws.amazon.com/lambda/pricing/)
- [AWS Free Tier](https://aws.amazon.com/free/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
