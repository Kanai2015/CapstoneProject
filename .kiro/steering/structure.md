# Project Structure

## Directory Layout

```
.
├── .kiro/
│   ├── specs/                    # Feature specifications
│   │   └── pdf-splitter-service/ # Main feature spec
│   │       ├── requirements.md   # Functional requirements
│   │       ├── design.md         # Architecture and design
│   │       └── tasks.md          # Implementation tasks
│   └── steering/                 # Project guidelines (this directory)
│
├── lambda/                       # AWS Lambda functions
│   ├── upload/                   # Upload Lambda
│   │   ├── handler.py            # Main handler
│   │   ├── requirements.txt      # Python dependencies
│   │   ├── setup.py              # Setup script
│   │   ├── pytest.ini            # Pytest configuration
│   │   ├── tests/                # Unit and property tests
│   │   └── venv/                 # Virtual environment (gitignored)
│   └── processing/               # Processing Lambda
│       ├── handler.py            # Main handler
│       ├── requirements.txt      # Python dependencies
│       ├── setup.py              # Setup script
│       ├── pytest.ini            # Pytest configuration
│       ├── tests/                # Unit and property tests
│       └── venv/                 # Virtual environment (gitignored)
│
├── dashboard/                    # React dashboard
│   ├── src/
│   │   ├── components/           # React components
│   │   ├── api/                  # API client
│   │   ├── utils/                # Utility functions
│   │   ├── types.ts              # TypeScript type definitions
│   │   ├── App.tsx               # Main app component
│   │   └── main.tsx              # Entry point
│   ├── dist/                     # Build output (gitignored)
│   ├── node_modules/             # Dependencies (gitignored)
│   ├── package.json              # NPM dependencies
│   ├── tsconfig.json             # TypeScript configuration
│   ├── vite.config.ts            # Vite build configuration
│   ├── jest.config.js            # Jest test configuration
│   └── build-and-deploy.sh       # Deployment script
│
└── infrastructure/               # Infrastructure as Code
    ├── terraform/
    │   ├── modules/              # Terraform modules
    │   │   ├── storage/          # S3 and DynamoDB
    │   │   ├── iam/              # IAM roles and policies
    │   │   ├── lambda/           # Lambda functions
    │   │   ├── api_gateway/      # API Gateway
    │   │   └── dashboard/        # S3 + CloudFront for dashboard
    │   ├── environments/         # Environment-specific configs
    │   ├── main.tf               # Main configuration
    │   ├── variables.tf          # Variable definitions
    │   └── outputs.tf            # Output definitions
    └── deploy-all.sh             # Full deployment script
```

## File Organization Conventions

### Lambda Functions

- Each Lambda has its own directory under `lambda/`
- `handler.py` contains the main handler function and business logic
- Tests are in `tests/` subdirectory with `test_*.py` naming
- Virtual environments (`venv/`) are gitignored
- Use `setup.py` for local development setup

### Dashboard

- Components in `src/components/` with co-located CSS files
- API client logic in `src/api/`
- Shared utilities in `src/utils/`
- Type definitions in `src/types.ts`
- Test files use `.test.ts` or `.test.tsx` suffix

### Infrastructure

- Terraform modules are organized by AWS service/function
- Each module has `main.tf`, `variables.tf`, and `outputs.tf`
- Environment-specific configs in `environments/` directory
- Root `main.tf` orchestrates all modules

## Naming Conventions

- **Python**: `snake_case` for functions, variables, files
- **TypeScript**: `camelCase` for functions/variables, `PascalCase` for components/types
- **Files**: `kebab-case` for config files, `PascalCase.tsx` for React components
- **Tests**: `test_*.py` (Python), `*.test.ts` (TypeScript)
- **Environment Variables**: `UPPER_SNAKE_CASE`

## Documentation

- Root-level docs for getting started and deployment
- Component-specific READMEs in subdirectories
- Specs in `.kiro/specs/` following requirements → design → tasks workflow
- Infrastructure docs in `infrastructure/` directory
