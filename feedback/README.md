# PDF Splitter Service

A serverless application that automatically processes PDF documents containing multiple invoices by splitting them at blank page boundaries.

## 🎯 New Here? Start Here!

**[GETTING_STARTED.md](GETTING_STARTED.md)** - Choose your path based on your goals

**Quick Start (5 minutes):**
```bash
# Windows
setup-dev-environment.bat

# Linux/Mac
chmod +x setup-dev-environment.sh
./setup-dev-environment.sh

# Then start the dashboard
cd dashboard && npm run dev
```

## 🚀 Quick Start

**New to the project? Start here:** [HOW_TO_RUN.md](HOW_TO_RUN.md) - Complete guide for all deployment options

### Run Locally (Recommended for Development)

```bash
# Windows
setup-dev-environment.bat

# Linux/Mac
chmod +x setup-dev-environment.sh
./setup-dev-environment.sh
```

Then start the dashboard:
```bash
cd dashboard
npm run dev
```

**See [QUICK_START_LOCAL.md](QUICK_START_LOCAL.md) for detailed instructions.**

### Deploy to AWS

Complete deployment (infrastructure + dashboard):
```bash
cd infrastructure
chmod +x deploy-all.sh
./deploy-all.sh dev
```

Or deploy step-by-step:
```bash
# 1. Deploy infrastructure
cd infrastructure/terraform
terraform init
terraform apply -var-file="environments/dev.tfvars"

# 2. Deploy dashboard
cd ../../dashboard
./build-and-deploy.sh <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>
```

**See [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md) and [infrastructure/DASHBOARD_DEPLOYMENT.md](infrastructure/DASHBOARD_DEPLOYMENT.md) for detailed instructions.**

## 📚 Documentation

### Getting Started
- **[HOW_TO_RUN.md](HOW_TO_RUN.md)** - 🌟 **START HERE** - Complete guide for running locally or deploying to AWS
- **[QUICK_START_LOCAL.md](QUICK_START_LOCAL.md)** - Get running locally in 5 minutes
- **[LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)** - Comprehensive local development guide with LocalStack
- **[LOCAL_VS_AWS.md](LOCAL_VS_AWS.md)** - Compare local vs AWS deployment options

### Deployment & Infrastructure
- **[infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)** - AWS deployment with Terraform
- **[infrastructure/DASHBOARD_DEPLOYMENT.md](infrastructure/DASHBOARD_DEPLOYMENT.md)** - Dashboard deployment to S3 + CloudFront
- **[infrastructure/terraform/README.md](infrastructure/terraform/README.md)** - Terraform configuration details

### Specifications
- **[.kiro/specs/pdf-splitter-service/requirements.md](.kiro/specs/pdf-splitter-service/requirements.md)** - Functional requirements
- **[.kiro/specs/pdf-splitter-service/design.md](.kiro/specs/pdf-splitter-service/design.md)** - Architecture and design
- **[.kiro/specs/pdf-splitter-service/tasks.md](.kiro/specs/pdf-splitter-service/tasks.md)** - Implementation tasks

## 🏗️ Architecture

The service consists of four main components:

1. **Upload Lambda** - Validates and stores PDFs to S3
2. **Processing Lambda** - Splits PDFs at blank pages
3. **Storage Layer** - S3 buckets and DynamoDB for metadata
4. **React Dashboard** - Web UI for uploads and monitoring (deployed to S3 + CloudFront)

### Architecture Diagrams

Comprehensive architecture diagrams are available in the [infrastructure/diagrams](infrastructure/diagrams/) directory:

- **[AWS Architecture](infrastructure/diagrams/aws-architecture.md)** - High-level overview of all AWS services and their relationships
- **[Component Interactions](infrastructure/diagrams/component-interaction.md)** - Detailed sequence diagrams for upload, processing, and query flows
- **[Deployment Architecture](infrastructure/diagrams/deployment-architecture.md)** - Infrastructure deployment structure and procedures

All diagrams use Mermaid syntax and render automatically in GitHub. See the [diagrams README](infrastructure/diagrams/README.md) for viewing options.

### Detailed Documentation

See [.kiro/specs/pdf-splitter-service/design.md](.kiro/specs/pdf-splitter-service/design.md) for detailed architecture and design decisions.

## Project Structure

```
.
├── lambda/
│   ├── upload/              # Upload Lambda function
│   │   ├── handler.py       # Main handler
│   │   ├── requirements.txt # Python dependencies
│   │   ├── setup.py         # Setup script
│   │   └── tests/           # Unit and property tests
│   └── processing/          # Processing Lambda function
│       ├── handler.py       # Main handler
│       ├── requirements.txt # Python dependencies
│       ├── setup.py         # Setup script
│       └── tests/           # Unit and property tests
├── dashboard/               # React dashboard
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── api/             # API client
│   │   ├── types.ts         # TypeScript types
│   │   ├── App.tsx          # Main app component
│   │   └── main.tsx         # Entry point
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
└── infrastructure/          # AWS infrastructure documentation
    └── aws-resources.md

```

## Quick Start

### Local Development

For detailed local development instructions, see **[LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)**.

Quick setup:

```bash
# Windows
setup-local.bat

# Linux/Mac
chmod +x setup-local.sh
./setup-local.sh
```

### Lambda Functions (Python)

1. **Create virtual environment for Upload Lambda:**
   ```bash
   cd lambda/upload
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On Linux/Mac
   pip install -r requirements.txt
   ```

2. **Create virtual environment for Processing Lambda:**
   ```bash
   cd lambda/processing
   python -m venv venv
   venv\Scripts\activate  # On Windows
   # source venv/bin/activate  # On Linux/Mac
   pip install -r requirements.txt
   ```

3. **Run tests:**
   ```bash
   pytest tests/
   ```

### React Dashboard

1. **Install dependencies:**
   ```bash
   cd dashboard
   npm install
   ```

2. **Run development server:**
   ```bash
   npm run dev
   ```

3. **Run tests:**
   ```bash
   npm test
   ```

4. **Build for production:**
   ```bash
   npm run build
   ```

### AWS Deployment

For AWS deployment instructions, see **[infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)**.

## AWS Infrastructure

See `infrastructure/aws-resources.md` for detailed AWS infrastructure requirements including:
- S3 buckets (uploads and outputs)
- DynamoDB table for metadata
- Lambda functions configuration
- API Gateway endpoints
- IAM roles and permissions

## Development Workflow

1. Implement Lambda functions following the task list in `.kiro/specs/pdf-splitter-service/tasks.md`
2. Write unit tests and property-based tests for each component
3. Implement React dashboard components
4. Deploy to AWS using the infrastructure configuration

## Testing

- **Unit Tests**: Verify specific examples and edge cases
- **Property-Based Tests**: Verify universal properties across all inputs
  - Python: Uses Hypothesis library (min 100 iterations)
  - TypeScript: Uses fast-check library (min 100 iterations)

## Requirements

- Python 3.11+
- Node.js 18+
- AWS Account with appropriate permissions
- AWS CLI configured

## License

Proprietary
