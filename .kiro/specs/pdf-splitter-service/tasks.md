# Implementation Plan: PDF Splitter Service

## Overview

This implementation plan breaks down the PDF Splitter Service into discrete coding tasks. The service consists of two AWS Lambda functions (Upload and Processing), S3 storage, DynamoDB for metadata, and a React dashboard. Tasks are organized to build incrementally, with testing integrated throughout to validate correctness early.

## Tasks

- [x] 1. Set up project structure and AWS infrastructure
  - Create directory structure for Lambda functions and React dashboard
  - Define AWS infrastructure requirements (S3 buckets, DynamoDB table, Lambda functions, API Gateway)
  - Set up Python virtual environment and install dependencies (boto3, PyPDF2, pytest, hypothesis)
  - Set up React project with TypeScript and install dependencies (react, axios, fast-check, jest)
  - _Requirements: 9.1, 9.2, 9.3, 9.4_

- [x] 2. Implement Upload Lambda - Core validation and storage
  - [x] 2.1 Create Upload Lambda handler and routing logic
    - Implement main `upload_handler(event, context)` function
    - Add request routing for POST /upload and GET /metadata endpoints
    - Parse API Gateway event structure
    - _Requirements: 1.1, 6.1_

  - [x] 2.2 Implement PDF validation module
    - Write `validate_pdf(file_bytes: bytes) -> bool` function
    - Check PDF magic bytes (%PDF header)
    - Validate file size is under 5 MB
    - _Requirements: 1.2, 1.3_

  - [ ]* 2.3 Write property test for PDF validation
    - **Property 2: Invalid File Type Rejection**
    - **Validates: Requirements 1.3**

  - [x] 2.4 Implement processing ID generation
    - Write `generate_processing_id() -> str` function using UUID
    - _Requirements: 4.6_

  - [ ]* 2.5 Write property test for processing ID uniqueness
    - **Property 8: Processing ID Uniqueness**
    - **Validates: Requirements 4.6**

  - [x] 2.6 Implement S3 upload functionality
    - Write `upload_to_s3_uploads(file_bytes, processing_id, filename) -> str` function
    - Use folder structure: {YYYY-MM-DD}/{processing_id}/{filename}
    - Set content-type to application/pdf
    - _Requirements: 5.1, 5.3, 5.6_

  - [ ]* 2.7 Write property test for S3 key structure and content-type
    - **Property 12: S3 Key Structure**
    - **Property 13: S3 Content-Type Header**
    - **Validates: Requirements 5.3, 5.6_

- [x] 3. Implement Upload Lambda - DynamoDB metadata operations
  - [x] 3.1 Create DynamoDB metadata module
    - Write `create_initial_metadata(processing_id, filename, file_size, s3_key)` function
    - Set initial status to "processing"
    - Include processing_timestamp in ISO 8601 format
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.8_

  - [ ]* 3.2 Write property test for metadata record creation
    - **Property 7: Metadata Record Creation**
    - **Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7**

  - [ ]* 3.3 Write property test for ISO 8601 timestamp format
    - **Property 9: ISO 8601 Timestamp Format**
    - **Validates: Requirements 4.4**

  - [x] 3.4 Implement metadata query function
    - Write `query_all_metadata() -> List[MetadataRecord]` function
    - Scan DynamoDB table for all records
    - Sort by processing_timestamp descending
    - _Requirements: 6.1_

  - [ ]* 3.5 Write unit tests for DynamoDB operations
    - Test metadata creation with valid inputs
    - Test query with empty table
    - Test error handling for DynamoDB failures
    - _Requirements: 4.9_

- [x] 4. Implement Upload Lambda - Error handling and API responses
  - [x] 4.1 Add error handling for upload flow
    - Handle file validation errors (400 status)
    - Handle S3 upload failures (500 status)
    - Handle DynamoDB write failures (500 status)
    - Log all errors to CloudWatch with processing ID
    - _Requirements: 8.1, 8.2, 8.4_

  - [ ]* 4.2 Write property test for error response security
    - **Property 19: Error Response Security**
    - **Validates: Requirements 8.6**

  - [x] 4.3 Format API Gateway responses
    - Return 202 with processing_id on success
    - Return 400 for invalid files
    - Return 413 for oversized files
    - Return 500 for server errors
    - Add CORS headers
    - _Requirements: 1.4, 1.5_

  - [ ]* 4.4 Write property test for valid PDF acceptance
    - **Property 1: Valid PDF Acceptance**
    - **Validates: Requirements 1.1, 1.4**

  - [ ]* 4.5 Write unit tests for error scenarios
    - Test missing file in request
    - Test malformed request body
    - Test S3 connection failures
    - _Requirements: 8.4_

- [x] 5. Checkpoint - Upload Lambda complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 6. Implement Processing Lambda - PDF download and blank page detection
  - [x] 6.1 Create Processing Lambda handler
    - Implement main `processing_handler(event, context)` function
    - Parse S3 event notification structure
    - Extract bucket name and object key from event
    - _Requirements: 1.6_

  - [x] 6.2 Implement S3 download functionality
    - Write `download_from_s3(bucket: str, key: str) -> bytes` function
    - Handle download errors and log failures
    - _Requirements: 2.1_

  - [x] 6.3 Implement blank page detection
    - Write `detect_blank_pages(pdf_document) -> List[int]` function
    - Check for absence of text content
    - Check for absence of visible images
    - Classify whitespace-only pages as blank
    - _Requirements: 3.1, 3.2, 3.3, 3.4_

  - [ ]* 6.4 Write property test for blank page detection
    - **Property 3: Blank Page Detection**
    - **Validates: Requirements 3.1, 3.2**

  - [ ]* 6.5 Write unit tests for blank page detection edge cases
    - Test page with only whitespace
    - Test page with text and images
    - Test empty PDF
    - _Requirements: 3.3_

- [x] 7. Implement Processing Lambda - PDF splitting logic
  - [x] 7.1 Implement PDF splitting function
    - Write `split_pdf(pdf_document, blank_pages: List[int]) -> List[bytes]` function
    - Split at blank page boundaries
    - Exclude blank pages from output
    - Handle case with no blank pages (return single PDF)
    - _Requirements: 2.2, 2.3, 2.4_

  - [ ]* 7.2 Write property test for blank pages as split points
    - **Property 4: Blank Pages Identified as Split Points**
    - **Validates: Requirements 2.1, 2.2**

  - [ ]* 7.3 Write property test for blank page exclusion
    - **Property 5: Blank Pages Excluded from Output**
    - **Validates: Requirements 2.3**

  - [x] 7.2 Implement output filename generation
    - Write `generate_output_filename(original_name: str, part_number: int) -> str` function
    - Use pattern: {original_name}_part_{N}.pdf
    - _Requirements: 2.5_

  - [ ]* 7.5 Write property test for output filename pattern
    - **Property 6: Output Filename Pattern**
    - **Validates: Requirements 2.5**

  - [ ]* 7.6 Write unit tests for splitting edge cases
    - Test PDF with no blank pages
    - Test PDF with only blank pages
    - Test single-page PDF
    - _Requirements: 2.4_

- [x] 8. Implement Processing Lambda - Output storage and metadata updates
  - [x] 8.1 Implement S3 output upload
    - Write `upload_to_s3_outputs(file_bytes, processing_id, filename) -> str` function
    - Use folder structure: {YYYY-MM-DD}/{processing_id}/{filename}
    - Set content-type to application/pdf
    - _Requirements: 5.2, 5.4, 5.6_

  - [ ]* 8.2 Write property test for S3 upload completion
    - **Property 11: S3 Upload Completion**
    - **Validates: Requirements 5.2**

  - [x] 8.3 Implement metadata update function
    - Write `update_metadata(processing_id, output_count, s3_output_prefix, status)` function
    - Update output_count field
    - Set status to "completed" or "failed"
    - _Requirements: 4.5, 4.8_

  - [ ]* 8.4 Write property test for output count accuracy
    - **Property 10: Output Count Accuracy**
    - **Validates: Requirements 4.5**

  - [ ]* 8.5 Write unit tests for metadata updates
    - Test successful completion update
    - Test failure status update
    - Test DynamoDB update errors
    - _Requirements: 4.9_

- [x] 9. Implement Processing Lambda - Error handling and logging
  - [x] 9.1 Add error handling for processing flow
    - Handle S3 download errors
    - Handle PDF parsing failures
    - Handle S3 upload failures
    - Handle DynamoDB update failures
    - Update metadata status to "failed" on errors
    - _Requirements: 8.3, 8.5_

  - [ ]* 9.2 Write property test for error logging
    - **Property 18: Error Logging**
    - **Validates: Requirements 8.1, 8.2**

  - [x] 9.3 Implement CloudWatch logging
    - Log all operations with processing ID
    - Use structured logging format: [{level}] [{processing_id}] {message}
    - Log S3 events, blank page detection, splitting results
    - _Requirements: 8.1, 8.2_

  - [ ]* 9.4 Write unit tests for error handling
    - Test corrupted PDF handling
    - Test S3 permission errors
    - Test timeout scenarios
    - _Requirements: 8.3, 8.5_

- [x] 10. Checkpoint - Processing Lambda complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 11. Implement React Dashboard - API client and data fetching
  - [x] 11.1 Create API client module
    - Write `uploadPDF(file: File, apiUrl: string) -> Promise<UploadResponse>` function
    - Write `fetchMetadata(apiUrl: string) -> Promise<MetadataRecord[]>` function
    - Handle network errors and API errors
    - _Requirements: 6.1, 7.1_

  - [ ]* 11.2 Write unit tests for API client
    - Test successful upload
    - Test upload with network error
    - Test metadata fetch
    - Test error response handling
    - _Requirements: 7.6_

  - [ ]* 11.3 Write property test for error message display
    - **Property 17: Error Message Display**
    - **Validates: Requirements 7.6**

- [x] 12. Implement React Dashboard - File upload component
  - [x] 12.1 Create FileUploadComponent
    - Implement drag-and-drop interface
    - Add file input with click-to-upload
    - Display upload progress indicator
    - Show success/error messages
    - _Requirements: 7.1, 7.4, 7.5_

  - [x] 12.2 Add client-side file validation
    - Validate file size (max 5 MB) before upload
    - Validate file type (PDF only) before upload
    - Display validation error messages
    - _Requirements: 7.2, 7.3_

  - [x] 12.3 Add user consent mechanism (Responsible AI)
    - Add Terms of Service and Privacy Policy documents
    - Create consent checkbox component
    - Require consent acceptance before enabling upload
    - Store consent acceptance timestamp
    - Display clear information about data handling
    - Add links to terms and privacy policy
    - _Requirements: Responsible AI - Privacy & Transparency_

  - [ ]* 12.3 Write property test for client-side file type validation
    - **Property 16: Client-Side File Type Validation**
    - **Validates: Requirements 7.3**

  - [ ]* 12.4 Write unit tests for FileUploadComponent
    - Test drag-and-drop functionality
    - Test file size validation
    - Test file type validation
    - Test upload success callback
    - Test consent checkbox functionality
    - Test upload button disabled state when consent not accepted
    - _Requirements: 7.2, 7.3, Responsible AI_

- [x] 13. Implement React Dashboard - Metadata table component
  - [x] 13.1 Create MetadataTableComponent
    - Display metadata in table format
    - Show columns: Filename, File Size, Processing Time, Output Count, Status
    - Handle empty state (no records)
    - _Requirements: 6.2, 6.4, 6.7_

  - [x] 13.2 Implement data formatting functions
    - Format file sizes (bytes → KB/MB)
    - Format timestamps (ISO 8601 → human-readable)
    - Format status display (processing, completed, failed)
    - _Requirements: 6.5, 6.6, 6.7_

  - [ ]* 13.3 Write property test for metadata display formatting
    - **Property 14: Dashboard Metadata Display**
    - **Validates: Requirements 6.2, 6.5, 6.6**

  - [x] 13.4 Implement metadata sorting
    - Sort records by processing_timestamp descending
    - _Requirements: 6.3_

  - [ ]* 13.5 Write property test for metadata sort order
    - **Property 15: Metadata Sort Order**
    - **Validates: Requirements 6.3**

  - [ ]* 13.6 Write unit tests for MetadataTableComponent
    - Test table rendering with data
    - Test empty state rendering
    - Test file size formatting
    - Test timestamp formatting
    - _Requirements: 6.4, 6.5, 6.6_

- [x] 14. Implement React Dashboard - Main App component
  - [x] 14.1 Create App component
    - Fetch metadata on component mount
    - Manage application state (metadata list, loading state)
    - Handle upload success callback (refresh metadata)
    - Render FileUploadComponent and MetadataTableComponent
    - _Requirements: 6.1, 7.5_

  - [ ]* 14.2 Write integration tests for App component
    - Test initial metadata fetch
    - Test metadata refresh after upload
    - Test loading states
    - Test error states
    - _Requirements: 6.1, 7.5_

- [x] 15. Checkpoint - React Dashboard complete
  - Ensure all tests pass, ask the user if questions arise.

- [x] 16. Configure AWS infrastructure
  - [x] 16.1 Set up S3 buckets
    - Create S3_Uploads_Bucket
    - Create S3_Outputs_Bucket
    - Configure S3 event notification on uploads bucket to trigger Processing Lambda
    - _Requirements: 9.4, 9.9_

  - [x] 16.2 Set up DynamoDB table
    - Create table with partition key "processing_id" (String)
    - Configure on-demand billing
    - _Requirements: 9.3, 9.5, 10.6_

  - [x] 16.3 Configure IAM roles and permissions
    - Create Upload Lambda role with S3 (uploads bucket), DynamoDB, CloudWatch Logs permissions
    - Create Processing Lambda role with S3 (both buckets), DynamoDB, CloudWatch Logs permissions
    - _Requirements: 9.6, 9.7_

  - [x] 16.4 Deploy Lambda functions
    - Package Upload Lambda with dependencies
    - Package Processing Lambda with dependencies
    - Configure Upload Lambda: Python 3.11, 256 MB memory, 10s timeout
    - Configure Processing Lambda: Python 3.11, 1024 MB memory, 60s timeout
    - _Requirements: 9.1, 10.4, 10.5_

  - [x] 16.5 Set up API Gateway
    - Create REST API
    - Configure POST /upload endpoint connected to Upload Lambda
    - Configure GET /metadata endpoint connected to Upload Lambda
    - Enable CORS
    - Configure 5 MB payload limit
    - _Requirements: 9.2, 9.8, 1.5_

  - [x] 16.6 Deploy React Dashboard to S3 with CloudFront
    - Create S3 bucket for dashboard static website hosting
    - Configure bucket for static website hosting
    - Build React dashboard for production
    - Upload dashboard build artifacts to S3 bucket
    - Create CloudFront distribution pointing to S3 bucket
    - Configure CloudFront with HTTPS and custom error pages
    - Set API endpoint environment variable for dashboard
    - Output CloudFront distribution URL
    - _Requirements: 7.1, 7.5_

- [ ] 17. Integration testing and validation
  - [ ]* 17.1 Write end-to-end integration tests
    - Test complete upload and split flow
    - Test dashboard query flow
    - Test error handling flow
    - Verify CloudWatch logs
    - _Requirements: 8.1_

  - [ ]* 17.2 Perform performance validation
    - Test Upload Lambda response time (< 2 seconds)
    - Test Processing Lambda execution time for various file sizes
    - Test concurrent Lambda invocations
    - Monitor memory usage
    - _Requirements: 10.1, 10.2, 10.3, 10.7_

- [-] 18. Security scanning and vulnerability assessment (findings only - no fixes)
  - [ ] 18.1 Scan Python Lambda dependencies for vulnerabilities
    - Run `pip-audit` or `safety` on lambda/upload/requirements.txt
    - Run `pip-audit` or `safety` on lambda/processing/requirements.txt
    - Identify and document any HIGH or CRITICAL vulnerabilities
    - Do NOT apply fixes or update packages
    - _Requirements: 8.6, 9.6, 9.7_

  - [ ] 18.2 Scan Node.js dashboard dependencies for vulnerabilities
    - Run `npm audit` on dashboard/package.json
    - Identify and document any HIGH or CRITICAL vulnerabilities
    - Do NOT run `npm audit fix` or update packages
    - _Requirements: 7.1, 8.6_

  - [ ] 18.3 Scan Terraform infrastructure code with tfsec
    - Install and run `tfsec` on infrastructure/terraform/
    - Identify and document security misconfigurations
    - Document any HIGH or CRITICAL issues (encryption, public access, IAM)
    - Do NOT modify Terraform code
    - _Requirements: 9.3, 9.4, 9.6, 9.7_

  - [ ] 18.4 Perform static code analysis on Python Lambda functions
    - Run `bandit` security linter on lambda/upload/handler.py
    - Run `bandit` security linter on lambda/processing/handler.py
    - Identify and document security issues (SQL injection, hardcoded secrets, etc.)
    - Document any HIGH or MEDIUM severity issues
    - Do NOT modify Python code
    - _Requirements: 1.2, 1.3, 8.6_

  - [ ] 18.5 Perform static code analysis on TypeScript dashboard code
    - Run `eslint` with security plugins on dashboard/src/
    - Identify and document findings for XSS, injection vulnerabilities, insecure practices
    - Document any security-related issues
    - Do NOT modify TypeScript code
    - _Requirements: 7.1, 7.3, 8.6_

  - [ ] 18.6 Review IAM permissions and policies
    - Audit Upload Lambda IAM role for least privilege
    - Audit Processing Lambda IAM role for least privilege
    - Identify overly permissive policies (e.g., s3:*, dynamodb:*)
    - Check for public access to S3 buckets
    - Verify CloudFront OAI configuration
    - Document all findings without making changes
    - _Requirements: 9.6, 9.7_

  - [ ] 18.7 Verify encryption configuration
    - Check if S3 buckets have encryption at rest enabled
    - Check if DynamoDB table encryption is enabled
    - Verify API Gateway uses HTTPS only
    - Verify CloudFront enforces HTTPS (redirect-to-https)
    - Check if Lambda environment variables are encrypted
    - Document all findings without making changes
    - _Requirements: 8.6, 9.4_

  - [ ] 18.8 Test input validation and sanitization
    - Test file upload with malicious filenames (path traversal, special chars)
    - Test file upload with non-PDF files disguised as PDFs
    - Test file upload with oversized files
    - Test API endpoints with malformed requests
    - Document validation gaps and vulnerabilities found
    - Do NOT modify validation code
    - _Requirements: 1.2, 1.3, 8.6_

  - [ ] 18.9 Review CORS and API Gateway configuration
    - Check if CORS is configured with specific origins (not wildcard *)
    - Check if API Gateway has appropriate throttling configured
    - Check if API Gateway request validation is enabled
    - Review API Gateway access logs configuration
    - Document all findings without making changes
    - _Requirements: 1.5, 9.8_

  - [ ] 18.10 Create comprehensive security scan report
    - Compile all security scan findings into comprehensive report
    - Categorize findings by severity (CRITICAL, HIGH, MEDIUM, LOW)
    - For each finding, document: description, location, severity, impact, recommendation
    - Include summary statistics (total findings by severity)
    - Provide prioritized remediation recommendations
    - Do NOT include remediation actions taken (findings only)
    - _Requirements: 8.6, 9.6, 9.7_

- [x] 19. Final checkpoint - Complete system validation
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 20. Create comprehensive documentation and AWS architecture diagrams
  - [ ] 20.1 Create AWS architecture diagram
    - Design high-level architecture diagram showing all AWS services
    - Include S3 buckets (uploads, outputs, dashboard), DynamoDB table, Lambda functions, API Gateway, CloudFront
    - Show data flow from user upload through processing to output
    - Illustrate S3 event triggers and Lambda invocations
    - Add security components (IAM roles, encryption)
    - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.6, 9.7_

  - [ ] 20.2 Create detailed component interaction diagram
    - Show sequence diagram for upload flow
    - Show sequence diagram for processing flow
    - Show sequence diagram for metadata query flow
    - Include error handling paths
    - Document API request/response formats
    - _Requirements: 1.1, 1.6, 2.1, 6.1_

  - [ ] 20.3 Document deployment architecture
    - Create infrastructure deployment diagram
    - Document Terraform module structure
    - Show environment configuration (dev/prod)
    - Include CloudFront distribution and S3 static hosting setup
    - Document DNS and domain configuration (if applicable)
    - _Requirements: 9.1, 9.2, 9.8_

  - [ ] 20.4 Create comprehensive README documentation
    - Write project overview and features
    - Document system architecture and components
    - Include setup and installation instructions
    - Add deployment guide with step-by-step instructions
    - Document environment variables and configuration
    - Include troubleshooting section
    - Add API documentation with examples
    - _Requirements: All requirements_

  - [ ] 20.5 Create operational runbook
    - Document monitoring and logging procedures
    - Include CloudWatch Logs access instructions
    - Document common operational tasks (deploy, rollback, scale)
    - Add incident response procedures
    - Include performance tuning guidelines
    - Document backup and disaster recovery procedures
    - _Requirements: 8.1, 8.2, 10.1, 10.2, 10.3_

  - [ ] 20.6 Create developer documentation
    - Document local development setup
    - Include testing procedures (unit, property, integration)
    - Add code structure and organization guide
    - Document Lambda function interfaces and contracts
    - Include API client usage examples
    - Add contribution guidelines
    - _Requirements: 9.1, 9.2_

  - [ ] 20.7 Create security documentation
    - Document IAM roles and permissions
    - Include data encryption details (at rest and in transit)
    - Document input validation and sanitization
    - Add security best practices
    - Include compliance considerations
    - Document incident response procedures
    - _Requirements: 1.2, 1.3, 8.6, 9.6, 9.7_

  - [x] 20.8 Generate architecture diagrams using AWS Diagram MCP
    - Use MCP diagram tool to create AWS architecture diagram
    - Generate component interaction diagrams
    - Create deployment architecture visualization
    - Export diagrams in PNG format
    - Include diagrams in documentation
    - _Requirements: 9.1, 9.2, 9.3, 9.4_

- [ ] 21. Final documentation checkpoint
  - Review all documentation for completeness and accuracy
  - Ensure diagrams are clear and properly labeled
  - Verify all links and references work correctly
  - Validate deployment instructions with fresh environment
  - Ask user for feedback on documentation quality

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties with minimum 100 iterations
- Unit tests validate specific examples and edge cases
- Checkpoints ensure incremental validation at key milestones
- AWS infrastructure setup (task 16) can be done using AWS Console, CloudFormation, or Terraform
- All Lambda functions use Python 3.11 runtime
- React dashboard uses TypeScript for type safety
