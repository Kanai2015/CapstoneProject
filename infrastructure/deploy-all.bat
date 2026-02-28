@echo off
REM Complete Deployment Script for PDF Splitter Service (Windows)

setlocal enabledelayedexpansion

echo ==========================================
echo PDF Splitter Service - Complete Deployment
echo ==========================================
echo.

REM Check if environment is provided
if "%~1"=="" (
    echo Error: Environment is required
    echo Usage: deploy-all.bat ^<environment^>
    echo Example: deploy-all.bat dev
    exit /b 1
)

set ENVIRONMENT=%~1
set TFVARS_FILE=terraform\environments\%ENVIRONMENT%.tfvars

REM Check if tfvars file exists
if not exist "%TFVARS_FILE%" (
    echo Warning: Environment file not found: %TFVARS_FILE%
    echo Using default variables from terraform.tfvars
    set TFVARS_FILE=
)

REM Step 1: Deploy Infrastructure
echo Step 1: Deploying Infrastructure with Terraform...
cd terraform

call terraform init

if not "%TFVARS_FILE%"=="" (
    call terraform plan -var-file="..\%TFVARS_FILE%"
    call terraform apply -var-file="..\%TFVARS_FILE%" -auto-approve
) else (
    call terraform plan
    call terraform apply -auto-approve
)

if errorlevel 1 (
    echo Terraform deployment failed!
    exit /b 1
)

echo [32m✓ Infrastructure deployed successfully[0m
echo.

REM Step 2: Get Terraform Outputs
echo Step 2: Retrieving deployment information...
for /f "delims=" %%i in ('terraform output -raw api_endpoint') do set API_ENDPOINT=%%i
for /f "delims=" %%i in ('terraform output -raw dashboard_bucket_name') do set DASHBOARD_BUCKET=%%i
for /f "delims=" %%i in ('terraform output -raw cloudfront_distribution_id') do set CLOUDFRONT_DISTRIBUTION_ID=%%i
for /f "delims=" %%i in ('terraform output -raw dashboard_url') do set DASHBOARD_URL=%%i

echo [32m✓ Deployment information retrieved[0m
echo   API Endpoint: %API_ENDPOINT%
echo   Dashboard Bucket: %DASHBOARD_BUCKET%
echo   CloudFront Distribution: %CLOUDFRONT_DISTRIBUTION_ID%
echo   Dashboard URL: %DASHBOARD_URL%
echo.

REM Step 3: Build and Deploy Dashboard
echo Step 3: Building and deploying dashboard...
cd ..\..\dashboard

call build-and-deploy.bat "%API_ENDPOINT%" "%DASHBOARD_BUCKET%" "%CLOUDFRONT_DISTRIBUTION_ID%"

if errorlevel 1 (
    echo Dashboard deployment failed!
    exit /b 1
)

echo [32m✓ Dashboard deployed successfully[0m
echo.

REM Step 4: Summary
echo ==========================================
echo Deployment Complete!
echo ==========================================
echo.

echo [32mYour PDF Splitter Service is now live![0m
echo.

echo Access your dashboard at:
echo %DASHBOARD_URL%
echo.

echo API Endpoints:
echo   Upload: %API_ENDPOINT%/upload
echo   Metadata: %API_ENDPOINT%/metadata
echo.

echo Next steps:
echo   1. Open the dashboard URL in your browser
echo   2. Upload a PDF file to test the service
echo   3. Monitor CloudWatch logs for any issues
echo.
echo To view logs:
echo   aws logs tail /aws/lambda/pdf-splitter-service-upload-%ENVIRONMENT% --follow
echo   aws logs tail /aws/lambda/pdf-splitter-service-processing-%ENVIRONMENT% --follow
echo.

endlocal
