# Requirements Document: PDF Splitter Service

## Introduction

The PDF Splitter Service is a cloud-based solution that automatically processes PDF documents containing multiple invoices by splitting them at blank page boundaries. The service provides a serverless API for PDF processing and a web-based dashboard for monitoring processed documents. This system enables businesses to efficiently separate batch-scanned invoice documents into individual files while maintaining comprehensive metadata for tracking and auditing purposes.

## Glossary

- **PDF_Splitter_Service**: The complete system including API, processing logic, storage, and dashboard
- **API_Gateway**: AWS API Gateway service that exposes HTTP endpoints for PDF upload and metadata queries
- **Upload_Lambda**: AWS Lambda function that handles PDF upload validation and storage
- **Processing_Lambda**: AWS Lambda function that performs PDF splitting triggered by S3 events
- **DynamoDB_Table**: AWS DynamoDB table that stores metadata about processed PDFs
- **React_Dashboard**: Web-based user interface for viewing processed PDF metadata
- **Blank_Page**: A PDF page containing no visible content or only whitespace
- **Split_Point**: A location in the PDF where a blank page indicates document separation
- **Metadata_Record**: Database entry containing file details, size, processing information, and status
- **Source_PDF**: The original uploaded PDF document before splitting
- **Output_PDF**: An individual PDF file created from splitting the source document
- **Processing_Timestamp**: ISO 8601 formatted datetime when PDF upload occurred
- **S3_Uploads_Bucket**: S3 bucket that stores original uploaded PDFs
- **S3_Outputs_Bucket**: S3 bucket that stores split PDF files

## Requirements

### Requirement 1: PDF Upload and Validation

**User Story:** As a business user, I want to upload PDF documents through an API, so that I can process batch-scanned invoices automatically.

#### Acceptance Criteria

1. WHEN a user submits a PDF file to the API endpoint, THE API_Gateway SHALL accept the file and forward it to the Upload_Lambda
2. WHEN a PDF file exceeds 5 MB, THE API_Gateway SHALL reject the upload and return an error response with status code 413
3. WHEN a non-PDF file is submitted, THE Upload_Lambda SHALL validate the file type and return an error response with status code 400
4. WHEN a valid PDF file is received, THE Upload_Lambda SHALL store it in the S3_Uploads_Bucket and return a success response with status code 202 and a processing identifier
5. THE API_Gateway SHALL support CORS headers to enable browser-based uploads from the React_Dashboard
6. WHEN a PDF is successfully uploaded to S3_Uploads_Bucket, THE system SHALL trigger the Processing_Lambda via S3 event notification

### Requirement 2: PDF Splitting Logic

**User Story:** As a business user, I want PDFs to be automatically split at blank pages, so that each invoice becomes a separate file.

#### Acceptance Criteria

1. WHEN processing a Source_PDF, THE Processing_Lambda SHALL identify all Blank_Pages within the document
2. WHEN a Blank_Page is detected, THE Processing_Lambda SHALL treat it as a Split_Point between documents
3. WHEN creating Output_PDFs, THE Processing_Lambda SHALL exclude Blank_Pages from the output files
4. WHEN a Source_PDF contains no Blank_Pages, THE Processing_Lambda SHALL treat the entire document as a single Output_PDF
5. WHEN splitting is complete, THE Processing_Lambda SHALL generate unique filenames for each Output_PDF using the pattern: {original_filename}_part_{N}.pdf where N is a sequential number

### Requirement 3: Blank Page Detection

**User Story:** As a system administrator, I want accurate blank page detection, so that documents are split correctly without losing content.

#### Acceptance Criteria

1. WHEN analyzing a PDF page, THE Processing_Lambda SHALL consider a page blank if it contains no text content
2. WHEN analyzing a PDF page, THE Processing_Lambda SHALL consider a page blank if it contains no visible images
3. WHEN a page contains only whitespace characters, THE Processing_Lambda SHALL classify it as a Blank_Page
4. THE Processing_Lambda SHALL process all pages in the Source_PDF sequentially to identify Split_Points

### Requirement 4: Metadata Storage

**User Story:** As a business user, I want metadata about processed PDFs stored in a database, so that I can track and audit document processing.

#### Acceptance Criteria

1. WHEN a Source_PDF is uploaded, THE Upload_Lambda SHALL create an initial Metadata_Record in the DynamoDB_Table with status "processing"
2. THE Metadata_Record SHALL include the original filename of the Source_PDF
3. THE Metadata_Record SHALL include the file size in bytes of the Source_PDF
4. THE Metadata_Record SHALL include the Processing_Timestamp in ISO 8601 format
5. WHEN splitting is complete, THE Processing_Lambda SHALL update the Metadata_Record with the count of Output_PDFs generated
6. THE Metadata_Record SHALL include a unique processing identifier
7. THE Metadata_Record SHALL include the S3 bucket locations where the Source_PDF and Output_PDFs are stored
8. THE Metadata_Record SHALL include a status field with values "processing", "completed", or "failed"
9. WHEN writing to DynamoDB fails, THE Upload_Lambda or Processing_Lambda SHALL log the error and return status code 500

### Requirement 5: Output File Storage

**User Story:** As a business user, I want split PDF files stored in cloud storage, so that I can retrieve individual invoices later.

#### Acceptance Criteria

1. WHEN the Upload_Lambda receives a valid PDF, THE Upload_Lambda SHALL upload it to the S3_Uploads_Bucket
2. WHEN Output_PDFs are generated, THE Processing_Lambda SHALL upload them to the S3_Outputs_Bucket
3. THE Upload_Lambda SHALL organize uploaded PDFs using the folder structure: {processing_date}/{processing_id}/
4. THE Processing_Lambda SHALL organize Output_PDFs using the folder structure: {processing_date}/{processing_id}/
5. WHEN uploading to S3 fails, THE Upload_Lambda or Processing_Lambda SHALL log the error and update metadata status to "failed"
6. THE Upload_Lambda and Processing_Lambda SHALL set appropriate content-type headers (application/pdf) for stored files

### Requirement 6: React Dashboard - Metadata Display

**User Story:** As a business user, I want to view processed PDF metadata in a web dashboard, so that I can monitor document processing activity.

#### Acceptance Criteria

1. WHEN the React_Dashboard loads, THE system SHALL fetch all Metadata_Records from the DynamoDB_Table via the Upload_Lambda
2. THE React_Dashboard SHALL display metadata in a table format with columns for filename, file size, processing timestamp, output count, and status
3. THE React_Dashboard SHALL sort metadata records by Processing_Timestamp in descending order (newest first)
4. WHEN no Metadata_Records exist, THE React_Dashboard SHALL display a message indicating no processed files
5. THE React_Dashboard SHALL format file sizes in human-readable units (KB, MB)
6. THE React_Dashboard SHALL format Processing_Timestamps in a user-friendly format (e.g., "Jan 15, 2024 10:30 AM")
7. THE React_Dashboard SHALL display the processing status for each record (processing, completed, failed)

### Requirement 7: React Dashboard - File Upload Interface

**User Story:** As a business user, I want to upload PDF files through the web dashboard, so that I can process documents without using API tools.

#### Acceptance Criteria

1. THE React_Dashboard SHALL provide a file upload interface with drag-and-drop support
2. WHEN a user selects a file larger than 5 MB, THE React_Dashboard SHALL display an error message before upload
3. WHEN a user selects a non-PDF file, THE React_Dashboard SHALL display an error message before upload
4. WHEN a file upload is in progress, THE React_Dashboard SHALL display a loading indicator
5. WHEN a file upload succeeds, THE React_Dashboard SHALL display a success message and refresh the metadata table
6. WHEN a file upload fails, THE React_Dashboard SHALL display the error message returned by the API

### Requirement 8: Error Handling and Logging

**User Story:** As a system administrator, I want comprehensive error handling and logging, so that I can troubleshoot processing issues.

#### Acceptance Criteria

1. WHEN any error occurs in the Upload_Lambda or Processing_Lambda, THE system SHALL log the error details to CloudWatch Logs
2. THE Upload_Lambda and Processing_Lambda SHALL include the processing identifier in all log messages for traceability
3. WHEN PDF parsing fails in the Processing_Lambda, THE Processing_Lambda SHALL update the metadata status to "failed" and log the error
4. WHEN an unexpected error occurs in the Upload_Lambda, THE Upload_Lambda SHALL return status code 500 with a generic error message
5. WHEN an unexpected error occurs in the Processing_Lambda, THE Processing_Lambda SHALL update the metadata status to "failed" and log the error
6. THE Upload_Lambda and Processing_Lambda SHALL not expose internal system details in error responses or logs

### Requirement 9: Infrastructure and Deployment

**User Story:** As a DevOps engineer, I want infrastructure defined as code, so that I can deploy and manage the service consistently.

#### Acceptance Criteria

1. THE system SHALL use AWS Lambda for serverless compute with two separate functions: Upload_Lambda and Processing_Lambda
2. THE system SHALL use AWS API Gateway for HTTP API endpoints connected to Upload_Lambda
3. THE system SHALL use AWS DynamoDB for metadata storage
4. THE system SHALL use AWS S3 with two buckets: S3_Uploads_Bucket and S3_Outputs_Bucket
5. THE DynamoDB_Table SHALL use a partition key named "processing_id" of type String
6. THE Upload_Lambda SHALL have appropriate IAM permissions for S3 (uploads bucket), DynamoDB, and CloudWatch Logs
7. THE Processing_Lambda SHALL have appropriate IAM permissions for S3 (both buckets), DynamoDB, and CloudWatch Logs
8. THE API_Gateway SHALL have resource paths /upload (POST) and /metadata (GET)
9. THE S3_Uploads_Bucket SHALL have an event notification configured to trigger Processing_Lambda on object creation

### Requirement 10: Performance and Scalability

**User Story:** As a business user, I want fast PDF processing, so that I can handle multiple documents efficiently.

#### Acceptance Criteria

1. WHEN a PDF file is uploaded, THE Upload_Lambda SHALL respond within 2 seconds
2. WHEN a PDF file is under 1 MB, THE Processing_Lambda SHALL complete processing within 10 seconds
3. WHEN a PDF file is between 1-5 MB, THE Processing_Lambda SHALL complete processing within 30 seconds
4. THE Upload_Lambda SHALL have a timeout configured for 10 seconds maximum
5. THE Processing_Lambda SHALL have a timeout configured for 60 seconds maximum
6. THE DynamoDB_Table SHALL support on-demand billing to handle variable workloads
7. THE S3_Uploads_Bucket and S3_Outputs_Bucket SHALL support concurrent uploads from multiple Lambda invocations
