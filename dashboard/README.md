# PDF Splitter Dashboard

React-based web dashboard for the PDF Splitter Service.

## Features

- Upload PDF files to the service
- View processing history and metadata
- Monitor upload and processing status
- Responsive design for desktop and mobile

## Development

### Prerequisites

- Node.js 18+
- npm or yarn

### Setup

```bash
# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Edit .env.local with your API endpoint
# VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod
```

### Run Development Server

```bash
npm run dev
```

The dashboard will be available at `http://localhost:3000`.

### Run Tests

```bash
# Run all tests
npm test

# Run tests in watch mode
npm run test:watch
```

### Build for Production

```bash
# Set API endpoint
export VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod

# Build
npm run build

# Preview build
npm run preview
```

## Deployment

### Deploy to AWS (S3 + CloudFront)

The dashboard is deployed as a static website on S3, served through CloudFront.

#### Prerequisites

1. AWS infrastructure deployed (see `../infrastructure/terraform/`)
2. AWS CLI configured
3. Terraform outputs available

#### Quick Deploy

```bash
# Linux/Mac
./build-and-deploy.sh <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>

# Windows
build-and-deploy.bat <API_ENDPOINT> <S3_BUCKET> <CLOUDFRONT_DISTRIBUTION_ID>
```

#### Example

```bash
./build-and-deploy.sh \
  https://abc123.execute-api.us-east-1.amazonaws.com/prod \
  pdf-splitter-service-dev-dashboard \
  E1234567890ABC
```

#### Get Deployment Values

After deploying infrastructure with Terraform:

```bash
cd ../infrastructure/terraform
terraform output api_endpoint
terraform output dashboard_bucket_name
terraform output cloudfront_distribution_id
```

### Manual Deployment

```bash
# 1. Build with API endpoint
export VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod
npm run build

# 2. Upload to S3
aws s3 sync dist/ s3://your-dashboard-bucket/ --delete

# 3. Invalidate CloudFront cache
aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

## Environment Variables

The dashboard uses Vite's environment variable system. All variables must be prefixed with `VITE_`:

- `VITE_API_ENDPOINT`: API Gateway endpoint URL (required)

### Local Development

Create `.env.local`:

```bash
VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod
```

### Production Build

Set environment variable before building:

```bash
export VITE_API_ENDPOINT=https://your-api-endpoint.amazonaws.com/prod
npm run build
```

## Project Structure

```
dashboard/
├── src/
│   ├── components/          # React components
│   │   ├── FileUpload.tsx   # File upload component
│   │   └── MetadataTable.tsx # Metadata display
│   ├── api/                 # API client
│   │   └── client.ts        # API functions
│   ├── utils/               # Utility functions
│   ├── types.ts             # TypeScript types
│   ├── App.tsx              # Main app component
│   └── main.tsx             # Entry point
├── public/                  # Static assets
├── dist/                    # Build output
├── package.json
├── tsconfig.json
├── vite.config.ts
└── jest.config.js
```

## API Integration

The dashboard connects to the API Gateway endpoints:

- `POST /upload` - Upload PDF files
- `GET /metadata` - Retrieve processing history

API client is configured in `src/api/client.ts`.

## Testing

### Unit Tests

Tests are written using Jest and React Testing Library:

```bash
npm test
```

### Property-Based Tests

Some tests use fast-check for property-based testing:

```bash
npm test -- client.test.ts
```

## Troubleshooting

### "Failed to fetch" Error

**Cause**: API endpoint is incorrect or not accessible.

**Solution**:
1. Verify API endpoint in `.env.local`
2. Check that API Gateway is deployed
3. Test API endpoint: `curl https://your-api-endpoint/metadata`
4. Verify CORS is configured in API Gateway

### Build Fails

**Cause**: Missing dependencies or TypeScript errors.

**Solution**:
```bash
npm install
npm run build
```

### CloudFront Shows Old Version

**Cause**: CloudFront cache not invalidated.

**Solution**:
```bash
aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

## Documentation

- [Dashboard Deployment Guide](../infrastructure/DASHBOARD_DEPLOYMENT.md)
- [Infrastructure README](../infrastructure/terraform/README.md)
- [Main README](../README.md)

## Technology Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Axios** - HTTP client
- **Jest** - Testing framework
- **React Testing Library** - Component testing
- **fast-check** - Property-based testing

## License

Proprietary
