@echo off
REM Dashboard Build and Deploy Script for Windows

setlocal enabledelayedexpansion

echo PDF Splitter Dashboard - Build and Deploy
echo ==========================================

REM Check if API endpoint is provided
if "%~1"=="" (
    echo Error: API endpoint is required
    echo Usage: build-and-deploy.bat ^<API_ENDPOINT^> [S3_BUCKET] [CLOUDFRONT_DISTRIBUTION_ID]
    echo Example: build-and-deploy.bat https://abc123.execute-api.us-east-1.amazonaws.com/prod pdf-splitter-service-dev-dashboard d1234567890abc
    exit /b 1
)

set API_ENDPOINT=%~1
set S3_BUCKET=%~2
set CLOUDFRONT_DISTRIBUTION_ID=%~3

REM Step 1: Build the dashboard with API endpoint
echo.
echo Step 1: Building dashboard...
set VITE_API_ENDPOINT=%API_ENDPOINT%
call npm run build

if errorlevel 1 (
    echo Build failed!
    exit /b 1
)

echo [32m✓ Build completed successfully[0m

REM Step 2: Upload to S3 (if bucket provided)
if not "%S3_BUCKET%"=="" (
    echo.
    echo Step 2: Uploading to S3...
    aws s3 sync dist/ s3://%S3_BUCKET%/ --delete
    
    if errorlevel 1 (
        echo S3 upload failed!
        exit /b 1
    )
    
    echo [32m✓ Uploaded to S3: s3://%S3_BUCKET%/[0m
) else (
    echo.
    echo Step 2: Skipping S3 upload (no bucket specified)
)

REM Step 3: Invalidate CloudFront cache (if distribution ID provided)
if not "%CLOUDFRONT_DISTRIBUTION_ID%"=="" (
    echo.
    echo Step 3: Invalidating CloudFront cache...
    aws cloudfront create-invalidation --distribution-id %CLOUDFRONT_DISTRIBUTION_ID% --paths "/*"
    
    if errorlevel 1 (
        echo CloudFront invalidation failed!
        exit /b 1
    )
    
    echo [32m✓ CloudFront cache invalidated[0m
) else (
    echo.
    echo Step 3: Skipping CloudFront invalidation (no distribution ID specified)
)

echo.
echo ==========================================
echo [32mDeployment completed successfully![0m
echo API Endpoint: %API_ENDPOINT%
if not "%S3_BUCKET%"=="" echo S3 Bucket: %S3_BUCKET%
if not "%CLOUDFRONT_DISTRIBUTION_ID%"=="" echo CloudFront Distribution: %CLOUDFRONT_DISTRIBUTION_ID%

endlocal
