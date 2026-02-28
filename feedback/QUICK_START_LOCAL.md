# Quick Start - Local Development

Get the PDF Splitter Service running locally in 5 minutes.

## Prerequisites

- Python 3.11+ installed
- Node.js 18+ installed
- Git (to clone the repository)

## One-Command Setup

### Windows
```bash
setup-dev-environment.bat
```

### Linux/Mac
```bash
chmod +x setup-dev-environment.sh
./setup-dev-environment.sh
```

This script will:
1. Set up Upload Lambda with virtual environment
2. Set up Processing Lambda with virtual environment
3. Install React Dashboard dependencies
4. Run all tests to verify everything works

## Manual Setup (If Script Fails)

### 1. Upload Lambda
```bash
cd lambda/upload
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
pytest tests/ -v
```

### 2. Processing Lambda
```bash
cd lambda/processing
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
pytest tests/ -v
```

### 3. React Dashboard
```bash
cd dashboard
npm install
npm test
npm run dev
```

## Running the Application

### Start the Dashboard
```bash
cd dashboard
npm run dev
```

The dashboard will open at: **http://localhost:5173**

### Test Lambda Functions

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
```

## What You Can Do Locally

### ✅ Available
- Run all unit tests
- Test PDF validation logic
- Test blank page detection
- Test PDF splitting logic
- Test metadata formatting
- Develop React dashboard UI
- Test API client logic

### ⚠️ Limited (Requires AWS or LocalStack)
- Upload PDFs to S3
- Store metadata in DynamoDB
- Trigger Lambda functions via S3 events
- Test API Gateway endpoints

## Next Steps

### For Full Local Testing
See **[LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)** for:
- LocalStack setup (simulates AWS locally)
- AWS SAM Local setup
- Integration testing
- Debugging tips

### For AWS Deployment
See **[infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)** for:
- Terraform deployment
- AWS resource setup
- Production configuration

## Common Commands

```bash
# Run all tests
cd lambda/upload && pytest tests/ -v
cd lambda/processing && pytest tests/ -v
cd dashboard && npm test

# Start dashboard dev server
cd dashboard && npm run dev

# Build dashboard for production
cd dashboard && npm run build

# Activate Python virtual environment
cd lambda/upload && venv\Scripts\activate  # Windows
cd lambda/upload && source venv/bin/activate  # Linux/Mac
```

## Troubleshooting

### "Python not found"
Install Python 3.11+ from https://www.python.org/

### "Node not found"
Install Node.js 18+ from https://nodejs.org/

### "Module not found" errors
Ensure virtual environment is activated:
```bash
cd lambda/upload
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### Tests failing
Run setup script again to reinstall dependencies

### Port 5173 already in use
Change port in `dashboard/vite.config.ts` or stop other Vite processes

## Project Structure

```
pdf-splitter-service/
├── lambda/
│   ├── upload/          # Upload Lambda (validation, S3 upload)
│   └── processing/      # Processing Lambda (PDF splitting)
├── dashboard/           # React dashboard (UI)
├── infrastructure/      # Terraform configs (AWS deployment)
├── LOCAL_DEVELOPMENT.md # Detailed local dev guide
└── setup-dev-environment.* # Quick setup scripts
```

## Need Help?

- **Local Development:** See [LOCAL_DEVELOPMENT.md](LOCAL_DEVELOPMENT.md)
- **AWS Deployment:** See [infrastructure/DEPLOYMENT.md](infrastructure/DEPLOYMENT.md)
- **Architecture:** See [.kiro/specs/pdf-splitter-service/design.md](.kiro/specs/pdf-splitter-service/design.md)
- **Requirements:** See [.kiro/specs/pdf-splitter-service/requirements.md](.kiro/specs/pdf-splitter-service/requirements.md)
