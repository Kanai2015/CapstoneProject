# Technology Stack

## Backend (Lambda Functions)

- **Language**: Python 3.11+
- **Framework**: AWS Lambda (serverless)
- **Key Libraries**:
  - `boto3` (AWS SDK)
  - `PyPDF2` (PDF processing)
  - `pytest` (testing)
  - `hypothesis` (property-based testing)
  - `moto` (AWS mocking for tests)
  - `reportlab` (PDF generation)

## Frontend (Dashboard)

- **Language**: TypeScript
- **Framework**: React 18
- **Build Tool**: Vite
- **Key Libraries**:
  - `axios` (HTTP client)
  - `jest` (testing)
  - `fast-check` (property-based testing)
  - `@testing-library/react` (component testing)

## Infrastructure

- **IaC Tool**: Terraform (AWS provider ~> 5.0)
- **Cloud Provider**: AWS
- **Services**: Lambda, S3, DynamoDB, API Gateway, CloudFront

## Common Commands

### Lambda Functions (Python)

```bash
# Setup virtual environment
cd lambda/upload  # or lambda/processing
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt

# Run tests
pytest tests/

# Run specific test markers
pytest -m unit
pytest -m property
```

### Dashboard (React)

```bash
cd dashboard

# Install dependencies
npm install

# Development server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Watch mode
npm run test:watch
```

### Infrastructure (Terraform)

```bash
cd infrastructure/terraform

# Initialize
terraform init

# Plan changes
terraform plan -var-file="environments/dev.tfvars"

# Apply changes
terraform apply -var-file="environments/dev.tfvars"

# Destroy resources
terraform destroy -var-file="environments/dev.tfvars"
```

### Full Deployment

```bash
# Windows
cd infrastructure
deploy-all.bat dev

# Linux/Mac
cd infrastructure
chmod +x deploy-all.sh
./deploy-all.sh dev
```

## Testing Standards

- **Unit Tests**: Verify specific examples and edge cases
- **Property-Based Tests**: Verify universal properties across inputs
  - Python: Hypothesis (min 100 iterations)
  - TypeScript: fast-check (min 100 iterations)
- **Test Markers**: Use pytest markers (`@pytest.mark.unit`, `@pytest.mark.property`)
- **Coverage**: Co-locate tests with source files when possible

## Environment Variables

- Lambda functions use environment variables for bucket names and table names
- Dashboard uses `VITE_API_ENDPOINT` for API configuration
- See `.env.example` files in each component directory

## Configuration 
- Do not hard code anything in the source code
- Put it in configuraiton file