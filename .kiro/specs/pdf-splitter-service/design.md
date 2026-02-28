# Design Document: PDF Splitter Service

## Overview

The PDF Splitter Service is a serverless application built on AWS that processes PDF documents containing multiple invoices separated by blank pages. The system consists of four main components:

1. **Upload API**: AWS Lambda function exposed through API Gateway that handles PDF upload validation and storage to S3
2. **Processing Lambda**: AWS Lambda function triggered by S3 events that performs PDF splitting and metadata storage
3. **Storage Layer**: S3 for PDF file storage and DynamoDB for metadata persistence
4. **Frontend Dashboard**: React-based web application for uploading PDFs and viewing processing history

The architecture follows an event-driven serverless pattern to minimize operational overhead and automatically scale with demand. The upload process is asynchronous: the Upload Lambda accepts and stores the PDF, then the Processing Lambda is triggered by the S3 upload event to perform the splitting operation.

## Architecture

### System Components

```mermaid
graph TB
    User[User/Browser]
    Dashboard[React Dashboard]
    APIGateway[API Gateway]
    UploadLambda[Upload Lambda]
    S3Upload[S3 Bucket - Uploads]
    S3Output[S3 Bucket - Outputs]
    ProcessingLambda[Processing Lambda]
    DynamoDB[DynamoDB Table]
    CloudWatch[CloudWatch Logs]
    
    User -->|Upload PDF| Dashboard
    Dashboard -->|HTTP POST| APIGateway
    APIGateway -->|Invoke| UploadLambda
    UploadLambda -->|Validate & Store| S3Upload
    S3Upload -->|S3 Event Trigger| ProcessingLambda
    ProcessingLambda -->|Read PDF| S3Upload
    ProcessingLambda -->|Split & Store| S3Output
    ProcessingLambda -->|Write Metadata| DynamoDB
    UploadLambda -->|Log Events| CloudWatch
    ProcessingLambda -->|Log Events| CloudWatch
    Dashboard -->|Query Metadata| APIGateway
    APIGateway -->|Invoke| UploadLambda
    UploadLambda -->|Read Metadata| DynamoDB
```

### Component Interactions

1. **Upload Flow**:
   - User uploads PDF through React Dashboard
   - Dashboard sends POST request to API Gateway `/upload` endpoint
   - API Gateway validates file size (max 5 MB) and invokes Upload Lambda
   - Upload Lambda validates PDF format and file size
   - Upload Lambda stores original PDF in S3 uploads bucket
   - Upload Lambda returns processing ID to user immediately
   - S3 upload event triggers Processing Lambda asynchronously

2. **Processing Flow**:
   - S3 upload event triggers Processing Lambda
   - Processing Lambda reads PDF from S3 uploads bucket
   - Processing Lambda detects blank pages and splits PDF
   - Processing Lambda stores output PDFs in S3 outputs bucket
   - Processing Lambda writes metadata to DynamoDB
   - Processing Lambda updates processing status

3. **Metadata Query Flow**:
   - Dashboard sends GET request to API Gateway `/metadata` endpoint
   - Upload Lambda queries DynamoDB for all metadata records
   - Upload Lambda returns formatted metadata to Dashboard
   - Dashboard displays records in table format

### AWS Infrastructure

- **API Gateway**: REST API with two endpoints (`/upload` POST, `/metadata` GET)
- **Upload Lambda**: Python 3.11 runtime, 256 MB memory, 10-second timeout (handles upload and metadata queries)
- **Processing Lambda**: Python 3.11 runtime, 1024 MB memory, 60-second timeout (handles PDF splitting)
- **S3 Buckets**: 
  - `uploads` bucket: Stores original uploaded PDFs, triggers Processing Lambda
  - `outputs` bucket: Stores split PDF files
- **DynamoDB Table**: On-demand billing, partition key `processing_id` (String)
- **IAM Roles**: 
  - Upload Lambda role: S3 read/write (uploads bucket), DynamoDB read/write, CloudWatch Logs
  - Processing Lambda role: S3 read (uploads bucket), S3 write (outputs bucket), DynamoDB write, CloudWatch Logs
- **S3 Event Notification**: Configured on uploads bucket to trigger Processing Lambda on object creation

## Components and Interfaces

### 1. API Gateway Endpoints

#### POST /upload
- **Purpose**: Accept PDF file uploads for processing
- **Request**:
  - Content-Type: `multipart/form-data`
  - Body: PDF file (max 5 MB)
- **Response**:
  - Success (202): `{"processing_id": "uuid", "message": "Upload accepted, processing started"}`
  - File too large (413): `{"error": "File exceeds 5 MB limit"}`
  - Invalid file (400): `{"error": "Invalid file format"}`
  - Server error (500): `{"error": "Internal server error"}`

#### GET /metadata
- **Purpose**: Retrieve all processed PDF metadata
- **Request**: No parameters
- **Response**:
  - Success (200): `{"items": [MetadataRecord, ...]}`
  - Server error (500): `{"error": "Failed to retrieve metadata"}`

### 2. Upload Lambda Function

#### Main Handler: `upload_handler(event, context)`
- **Input**: API Gateway event with PDF file or metadata query request
- **Output**: API Gateway response with status code and body
- **Responsibilities**:
  - Route requests to upload or metadata query handlers
  - Validate PDF file format and size
  - Generate unique processing ID
  - Store original PDF in S3 uploads bucket
  - Create initial metadata record with "processing" status
  - Return processing ID to client
  - Handle exceptions and format error responses
  - Log all operations to CloudWatch

#### Upload Module Functions

**Function: `validate_pdf(file_bytes: bytes) -> bool`**
- Validates that file is a valid PDF format
- Returns True if valid, False otherwise
- Uses PDF magic bytes check (starts with `%PDF`)

**Function: `generate_processing_id() -> str`**
- Generates unique UUID for processing identifier
- Returns UUID as string

**Function: `upload_to_s3_uploads(file_bytes: bytes, processing_id: str, filename: str) -> str`**
- Uploads original PDF to S3 uploads bucket
- Key format: `{YYYY-MM-DD}/{processing_id}/{filename}`
- Sets content-type to `application/pdf`
- Returns S3 object key
- Raises exception on upload failure

**Function: `create_initial_metadata(processing_id: str, filename: str, file_size: int, s3_key: str) -> None`**
- Creates metadata record in DynamoDB with status "processing"
- Includes processing_id, original_filename, file_size_bytes, processing_timestamp, s3_upload_key
- Sets output_count to 0 initially
- Raises exception on write failure

**Function: `query_all_metadata() -> List[MetadataRecord]`**
- Scans DynamoDB table for all records
- Returns list of metadata records sorted by timestamp (descending)
- Raises exception on query failure

### 3. Processing Lambda Function

#### Main Handler: `processing_handler(event, context)`
- **Input**: S3 event notification with bucket and object key
- **Output**: None (asynchronous processing)
- **Responsibilities**:
  - Extract S3 bucket and key from event
  - Download PDF from S3 uploads bucket
  - Detect blank pages and split PDF
  - Upload output PDFs to S3 outputs bucket
  - Update metadata record with results
  - Handle exceptions and log errors
  - Update metadata status to "completed" or "failed"

#### PDF Processing Module

**Function: `download_from_s3(bucket: str, key: str) -> bytes`**
- Downloads PDF file from S3
- Returns file bytes
- Raises exception on download failure

**Function: `detect_blank_pages(pdf_document) -> List[int]`**
- Analyzes each page in PDF document
- Returns list of page numbers that are blank (0-indexed)
- A page is blank if:
  - Contains no text content
  - Contains no visible images
  - Contains only whitespace characters

**Function: `split_pdf(pdf_document, blank_pages: List[int]) -> List[bytes]`**
- Splits PDF at blank page boundaries
- Excludes blank pages from output
- Returns list of PDF byte streams (one per split document)
- If no blank pages, returns single PDF with all content

**Function: `generate_output_filename(original_name: str, part_number: int) -> str`**
- Creates filename pattern: `{original_name}_part_{part_number}.pdf`
- Removes `.pdf` extension from original name before appending part number

#### Storage Module

**Function: `upload_to_s3_outputs(file_bytes: bytes, processing_id: str, filename: str) -> str`**
- Uploads split PDF to S3 outputs bucket
- Key format: `{YYYY-MM-DD}/{processing_id}/{filename}`
- Sets content-type to `application/pdf`
- Returns S3 object URL
- Raises exception on upload failure

**Function: `update_metadata(processing_id: str, output_count: int, s3_output_prefix: str, status: str) -> None`**
- Updates metadata record in DynamoDB
- Sets output_count, s3_output_prefix, and status fields
- Status can be "completed" or "failed"
- Raises exception on write failure

### 3. React Dashboard

#### Components

**FileUploadComponent**
- Drag-and-drop file upload interface
- File validation (size, type) before upload
- Progress indicator during upload
- Success/error message display
- Props:
  - `onUploadSuccess: () => void` - Callback after successful upload
  - `apiEndpoint: string` - API Gateway URL

**MetadataTableComponent**
- Displays processed PDF metadata in table format
- Columns: Filename, File Size, Processing Time, Output Count, Processing ID
- Sorts by processing timestamp (newest first)
- Formats file sizes (bytes → KB/MB)
- Formats timestamps (ISO 8601 → human-readable)
- Props:
  - `metadata: MetadataRecord[]` - Array of metadata records
  - `loading: boolean` - Loading state indicator

**App Component**
- Main application container
- Fetches metadata on mount and after successful uploads
- Manages application state (metadata list, loading state)
- Renders FileUploadComponent and MetadataTableComponent

#### API Client

**Function: `uploadPDF(file: File, apiUrl: string) -> Promise<UploadResponse>`**
- Sends multipart/form-data POST request to `/upload`
- Returns processing ID on success
- Throws error with message on failure

**Function: `fetchMetadata(apiUrl: string) -> Promise<MetadataRecord[]>`**
- Sends GET request to `/metadata`
- Returns array of metadata records
- Throws error on failure

## Data Models

### MetadataRecord

Stored in DynamoDB and returned to Dashboard:

```python
{
    "processing_id": str,        # UUID, partition key
    "original_filename": str,    # Original uploaded filename
    "file_size_bytes": int,      # Size of original file in bytes
    "processing_timestamp": str, # ISO 8601 format (e.g., "2024-01-15T10:30:00Z")
    "output_count": int,         # Number of split PDFs generated (0 while processing)
    "s3_upload_key": str,        # S3 key for original uploaded PDF
    "s3_output_prefix": str,     # S3 folder path for output PDFs (e.g., "2024-01-15/uuid/")
    "status": str                # "processing", "completed", or "failed"
}
```

### UploadResponse

Returned by Upload Lambda after successful upload:

```python
{
    "processing_id": str,
    "message": str
}
```

### S3Event

Received by Processing Lambda from S3:

```python
{
    "Records": [
        {
            "s3": {
                "bucket": {"name": str},
                "object": {"key": str}
            }
        }
    ]
}
```

### ErrorResponse

Returned by Lambda on errors:

```python
{
    "error": str  # Human-readable error message
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Valid PDF Acceptance
*For any* valid PDF file under 5 MB, when submitted to the API endpoint, the system should accept it and return a 202 status code with a processing identifier.

**Validates: Requirements 1.1, 1.4**

### Property 2: Invalid File Type Rejection
*For any* non-PDF file submitted to the API, the Lambda function should reject it and return a 400 status code with an error message.

**Validates: Requirements 1.3**

### Property 3: Blank Page Detection
*For any* PDF page, the system should classify it as blank if and only if it contains no text content and no visible images (only whitespace is considered blank).

**Validates: Requirements 3.1, 3.2**

### Property 4: Blank Pages Identified as Split Points
*For any* PDF document with blank pages, when processed, the system should identify all blank pages and use them as boundaries for splitting the document.

**Validates: Requirements 2.1, 2.2**

### Property 5: Blank Pages Excluded from Output
*For any* PDF document that is split, none of the output PDF files should contain any blank pages.

**Validates: Requirements 2.3**

### Property 6: Output Filename Pattern
*For any* original filename and split operation producing N output files, each output filename should follow the pattern `{original_name}_part_{i}.pdf` where i ranges from 1 to N sequentially.

**Validates: Requirements 2.5**

### Property 7: Metadata Record Creation
*For any* successfully processed PDF, a metadata record should be created in DynamoDB containing all required fields: processing_id, original_filename, file_size_bytes, processing_timestamp, output_count, s3_bucket, and s3_prefix.

**Validates: Requirements 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7**

### Property 8: Processing ID Uniqueness
*For any* set of processed PDFs, all processing identifiers should be unique (no duplicates).

**Validates: Requirements 4.6**

### Property 9: ISO 8601 Timestamp Format
*For any* metadata record, the processing_timestamp field should be a valid ISO 8601 formatted string.

**Validates: Requirements 4.4**

### Property 10: Output Count Accuracy
*For any* processed PDF that produces N output files, the metadata record's output_count field should equal N.

**Validates: Requirements 4.5**

### Property 11: S3 Upload Completion
*For any* PDF split operation producing N output files, exactly N files should be uploaded to S3.

**Validates: Requirements 5.1**

### Property 12: S3 Key Structure
*For any* uploaded output PDF, the S3 key should follow the pattern `{YYYY-MM-DD}/{processing_id}/{filename}` where YYYY-MM-DD is the processing date.

**Validates: Requirements 5.2**

### Property 13: S3 Content-Type Header
*For any* PDF file uploaded to S3, the content-type metadata should be set to `application/pdf`.

**Validates: Requirements 5.4**

### Property 14: Dashboard Metadata Display
*For any* metadata record displayed in the dashboard, the rendered output should include formatted filename, file size (in KB/MB), human-readable timestamp, and output count.

**Validates: Requirements 6.2, 6.5, 6.6**

### Property 15: Metadata Sort Order
*For any* list of metadata records displayed in the dashboard, they should be sorted by processing_timestamp in descending order (newest first).

**Validates: Requirements 6.3**

### Property 16: Client-Side File Type Validation
*For any* non-PDF file selected in the dashboard upload interface, an error message should be displayed before any upload attempt.

**Validates: Requirements 7.3**

### Property 17: Error Message Display
*For any* failed upload request, the dashboard should display the error message returned by the API.

**Validates: Requirements 7.6**

### Property 18: Error Logging
*For any* error that occurs during Lambda execution, an error log entry should be written to CloudWatch Logs containing the error details and processing identifier.

**Validates: Requirements 8.1, 8.2**

### Property 19: Error Response Security
*For any* error response returned by the Lambda function, the message should not contain internal system details such as stack traces, file paths, or database connection strings.

**Validates: Requirements 8.5**

## Error Handling

### Upload Lambda Error Handling

The Upload Lambda implements error handling for the upload phase:

1. **File Validation Errors** (400 Bad Request):
   - Invalid file format (not a PDF)
   - Missing file in request
   - Malformed request body

2. **File Size Errors** (413 Payload Too Large):
   - File exceeds 5 MB limit
   - Handled at API Gateway level

3. **Storage Errors** (500 Internal Server Error):
   - S3 upload failures
   - DynamoDB write failures
   - Network connectivity issues

4. **Unexpected Errors** (500 Internal Server Error):
   - Unhandled exceptions
   - Runtime errors

### Processing Lambda Error Handling

The Processing Lambda implements error handling for the processing phase:

1. **S3 Download Errors**:
   - File not found in S3
   - Permission errors
   - Network failures
   - Updates metadata status to "failed"

2. **PDF Processing Errors**:
   - Corrupted PDF file
   - PDF parsing failures
   - Unsupported PDF features
   - Updates metadata status to "failed"

3. **Storage Errors**:
   - S3 upload failures for output PDFs
   - DynamoDB update failures
   - Updates metadata status to "failed"

4. **Unexpected Errors**:
   - Unhandled exceptions
   - Memory/timeout issues
   - Updates metadata status to "failed"

### Error Response Format

All errors follow a consistent JSON format:

```python
{
    "error": "Human-readable error message",
    "processing_id": "uuid"  # Included when available
}
```

### Logging Strategy

- All errors logged to CloudWatch with ERROR level
- All successful operations logged with INFO level
- Processing ID included in all log messages for traceability
- Structured logging format: `[{level}] [{processing_id}] {message}`
- Upload Lambda logs: Upload events, validation results, S3 upload status
- Processing Lambda logs: S3 download, blank page detection, splitting results, output uploads

### Dashboard Error Handling

The React dashboard handles errors gracefully:

1. **Network Errors**: Display "Unable to connect to server" message
2. **API Errors**: Display error message from API response
3. **Validation Errors**: Display inline validation messages
4. **Loading States**: Show loading indicators during async operations
5. **Processing Status**: Display status from metadata (processing, completed, failed)

## Testing Strategy

### Dual Testing Approach

The PDF Splitter Service requires both unit testing and property-based testing for comprehensive coverage:

- **Unit Tests**: Verify specific examples, edge cases, and error conditions
- **Property Tests**: Verify universal properties across all inputs

Together, these approaches provide comprehensive coverage where unit tests catch concrete bugs and property tests verify general correctness.

### Property-Based Testing

**Library Selection**: Use **Hypothesis** for Python (Lambda function) and **fast-check** for TypeScript/JavaScript (React dashboard).

**Configuration**:
- Minimum 100 iterations per property test
- Each test must reference its design document property
- Tag format: `# Feature: pdf-splitter-service, Property {number}: {property_text}`

**Property Test Coverage**:
- Each correctness property (1-19) must be implemented as a single property-based test
- Tests should generate random valid inputs within constraints
- Tests should verify the property holds for all generated inputs

**Example Property Test Structure** (Python/Hypothesis):

```python
from hypothesis import given, strategies as st

@given(st.binary(min_size=100, max_size=5*1024*1024))
def test_valid_pdf_acceptance(pdf_bytes):
    """
    Feature: pdf-splitter-service, Property 1: Valid PDF Acceptance
    For any valid PDF file under 5 MB, when submitted to the API endpoint,
    the system should accept it and return a 202 status code with a processing identifier.
    """
    # Ensure pdf_bytes is a valid PDF
    assume(is_valid_pdf(pdf_bytes))
    
    response = upload_pdf(pdf_bytes)
    
    assert response.status_code == 202
    assert "processing_id" in response.json()
    assert is_valid_uuid(response.json()["processing_id"])
```

### Unit Testing

**Unit Test Focus Areas**:
- Specific examples demonstrating correct behavior
- Edge cases (empty PDFs, single-page PDFs, PDFs with only blank pages)
- Error conditions (corrupted files, network failures, database errors)
- Integration points between components

**Unit Test Coverage**:
- PDF validation logic
- Blank page detection algorithm
- PDF splitting logic
- Filename generation
- Metadata formatting
- S3 upload operations
- DynamoDB operations
- API Gateway integration
- React component rendering
- Dashboard API client

**Example Unit Test Structure** (Python/pytest):

```python
def test_blank_page_detection_empty_page():
    """Test that a page with no content is detected as blank"""
    pdf = create_pdf_with_pages([
        {"text": "Invoice 1", "images": []},
        {"text": "", "images": []},  # Blank page
        {"text": "Invoice 2", "images": []}
    ])
    
    blank_pages = detect_blank_pages(pdf)
    
    assert blank_pages == [1]  # Second page (0-indexed)

def test_split_pdf_no_blank_pages():
    """Test that PDF with no blank pages returns single output"""
    pdf = create_pdf_with_pages([
        {"text": "Page 1"},
        {"text": "Page 2"},
        {"text": "Page 3"}
    ])
    
    outputs = split_pdf(pdf, blank_pages=[])
    
    assert len(outputs) == 1
    assert get_page_count(outputs[0]) == 3
```

### Integration Testing

Integration tests verify end-to-end flows:

1. **Upload and Split Flow**:
   - Upload PDF → Verify split → Check S3 storage → Verify DynamoDB metadata

2. **Dashboard Query Flow**:
   - Process multiple PDFs → Query metadata → Verify dashboard display

3. **Error Handling Flow**:
   - Trigger various errors → Verify error responses → Check CloudWatch logs

### Test Environment

- **Lambda Testing**: Use moto library to mock AWS services (S3, DynamoDB)
- **S3 Event Testing**: Mock S3 event notifications to trigger Processing Lambda
- **React Testing**: Use React Testing Library and Jest
- **API Testing**: Use requests library with local API Gateway emulation
- **CI/CD**: Run all tests on every commit, require 100% property test pass rate

### Performance Testing

While not part of property-based testing, performance should be validated:

- Test Upload Lambda response time (should be < 2 seconds for all file sizes)
- Test Processing Lambda execution time for PDFs of various sizes (100 KB, 1 MB, 5 MB)
- Verify Processing Lambda execution stays within timeout limits
- Monitor memory usage during processing
- Test concurrent Lambda invocations
- Test S3 event trigger latency

### Test Data Generation

For property-based tests, generate realistic test data:

- **PDF Generation**: Use reportlab or PyPDF2 to create valid PDFs with varying content
- **Blank Pages**: Generate pages with no text/images
- **File Sizes**: Generate PDFs ranging from 1 KB to 5 MB
- **Filenames**: Generate valid and edge-case filenames (special characters, long names)
- **Metadata**: Generate random but valid metadata records
- **S3 Events**: Generate valid S3 event notification structures
