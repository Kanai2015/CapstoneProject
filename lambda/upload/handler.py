# Upload Lambda Handler
# This Lambda function handles PDF upload validation and metadata queries

import json
import boto3
import uuid
import base64
import os
from decimal import Decimal
from datetime import datetime, timezone
from typing import Dict, Any, List, Tuple, Optional
from io import BytesIO

# AWS clients
s3_client = None
dynamodb = None

def _get_s3_client():
    """Get or create S3 client"""
    global s3_client
    if s3_client is None:
        s3_client = boto3.client('s3')
    return s3_client

def _get_dynamodb_resource():
    """Get or create DynamoDB resource"""
    global dynamodb
    if dynamodb is None:
        dynamodb = boto3.resource('dynamodb')
    return dynamodb

# Environment variables (set in Lambda configuration)
UPLOADS_BUCKET = os.environ.get('UPLOADS_BUCKET', 'pdf-splitter-uploads')
METADATA_TABLE = os.environ.get('METADATA_TABLE', 'PDF_Metadata_Table')

# Constants
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB in bytes
PDF_MAGIC_BYTES = b'%PDF'


def convert_decimal(obj: Any) -> Any:
    """
    Convert Decimal objects to int or float for JSON serialization
    DynamoDB returns numbers as Decimal objects which are not JSON serializable
    
    Args:
        obj: Object that may contain Decimal values
        
    Returns:
        Object with Decimal values converted to int or float
    """
    if isinstance(obj, list):
        return [convert_decimal(item) for item in obj]
    elif isinstance(obj, dict):
        return {key: convert_decimal(value) for key, value in obj.items()}
    elif isinstance(obj, Decimal):
        # Convert to int if it's a whole number, otherwise float
        if obj % 1 == 0:
            return int(obj)
        else:
            return float(obj)
    else:
        return obj


def validate_pdf(file_bytes: bytes) -> bool:
    """
    Validate that file is a valid PDF format and within size limits
    
    Args:
        file_bytes: The file content as bytes
        
    Returns:
        True if valid PDF, False otherwise
    """
    # Check if file is empty
    if not file_bytes or len(file_bytes) == 0:
        return False
    
    # Check file size (max 5 MB)
    if len(file_bytes) > MAX_FILE_SIZE:
        return False
    
    # Check PDF magic bytes (%PDF header)
    if not file_bytes.startswith(PDF_MAGIC_BYTES):
        return False
    
    return True


def generate_processing_id() -> str:
    """
    Generate a unique processing identifier using UUID
    
    Returns:
        UUID string for processing identifier
    """
    return str(uuid.uuid4())


def upload_to_s3_uploads(file_bytes: bytes, processing_id: str, filename: str) -> str:
    """
    Upload PDF file to S3 uploads bucket
    
    Args:
        file_bytes: The PDF file content as bytes
        processing_id: Unique processing identifier
        filename: Original filename
        
    Returns:
        S3 object key where file was uploaded
        
    Raises:
        Exception: If S3 upload fails
    """
    # Generate S3 key with folder structure: {YYYY-MM-DD}/{processing_id}/{filename}
    current_date = datetime.now().strftime('%Y-%m-%d')
    s3_key = f"{current_date}/{processing_id}/{filename}"
    
    try:
        # Upload to S3 with content-type set to application/pdf
        _get_s3_client().put_object(
            Bucket=UPLOADS_BUCKET,
            Key=s3_key,
            Body=file_bytes,
            ContentType='application/pdf'
        )
        
        print(f"[INFO] [{processing_id}] Successfully uploaded to S3: {s3_key}")
        return s3_key
        
    except Exception as e:
        print(f"[ERROR] [{processing_id}] Failed to upload to S3: {str(e)}")
        raise Exception(f"S3 upload failed: {str(e)}")

def create_initial_metadata(processing_id: str, filename: str, file_size: int, s3_key: str) -> None:
    """
    Create initial metadata record in DynamoDB with status "processing"
    
    Args:
        processing_id: Unique processing identifier
        filename: Original filename
        file_size: File size in bytes
        s3_key: S3 object key where file was uploaded
        
    Raises:
        Exception: If DynamoDB write fails
    """
    try:
        # Get DynamoDB table
        table = _get_dynamodb_resource().Table(METADATA_TABLE)
        
        # Generate ISO 8601 timestamp
        processing_timestamp = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
        
        # Create metadata record
        item = {
            'processing_id': processing_id,
            'original_filename': filename,
            'file_size_bytes': file_size,
            'processing_timestamp': processing_timestamp,
            's3_upload_key': s3_key,
            'output_count': 0,
            's3_output_prefix': '',
            'status': 'processing'
        }
        
        # Write to DynamoDB
        table.put_item(Item=item)
        
        print(f"[INFO] [{processing_id}] Created initial metadata record")
        
    except Exception as e:
        print(f"[ERROR] [{processing_id}] Failed to create metadata: {str(e)}")
        raise Exception(f"DynamoDB write failed: {str(e)}")


def query_all_metadata() -> List[Dict[str, Any]]:
    """
    Query all metadata records from DynamoDB
    Scan DynamoDB table for all records and sort by processing_timestamp descending
    
    Returns:
        List of metadata records sorted by timestamp (newest first)
        
    Raises:
        Exception: If DynamoDB query fails
    """
    try:
        # Get DynamoDB table
        table = _get_dynamodb_resource().Table(METADATA_TABLE)
        
        # Scan table for all records
        response = table.scan()
        items = response.get('Items', [])
        
        # Handle pagination if there are more items
        while 'LastEvaluatedKey' in response:
            response = table.scan(ExclusiveStartKey=response['LastEvaluatedKey'])
            items.extend(response.get('Items', []))
        
        # Convert Decimal values to int/float for JSON serialization
        items = convert_decimal(items)
        
        # Sort by processing_timestamp descending (newest first)
        sorted_items = sorted(
            items,
            key=lambda x: x.get('processing_timestamp', ''),
            reverse=True
        )
        
        print(f"[INFO] Retrieved {len(sorted_items)} metadata records")
        return sorted_items
        
    except Exception as e:
        print(f"[ERROR] Failed to query metadata: {str(e)}")
        raise Exception(f"DynamoDB query failed: {str(e)}")


def upload_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main handler for Upload Lambda
    Routes requests to upload or metadata query handlers
    """
    try:
        # Parse API Gateway event
        http_method = event.get('httpMethod', '')
        path = event.get('path', '')
        
        # Handle CORS preflight requests
        if http_method == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                    'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
                },
                'body': ''
            }
        
        # Route based on method and path
        if http_method == 'POST' and path == '/upload':
            return handle_upload(event)
        elif http_method == 'GET' and path == '/metadata':
            return handle_metadata_query(event)
        else:
            return {
                'statusCode': 404,
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                    'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
                },
                'body': json.dumps({'error': 'Endpoint not found'})
            }
    except Exception as e:
        print(f"[ERROR] Unexpected error in upload_handler: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
            },
            'body': json.dumps({'error': 'Internal server error'})
        }


def handle_upload(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle PDF upload requests
    Validates PDF, uploads to S3, creates metadata record
    
    Returns:
        API Gateway response with status code and body
    """
    processing_id = None
    
    try:
        # Parse multipart/form-data from API Gateway event
        file_bytes, filename = parse_multipart_request(event)
        
        if file_bytes is None or filename is None:
            print(f"[ERROR] Missing file in request")
            return create_error_response(400, "Missing file in request")
        
        # Generate processing ID early for logging
        processing_id = generate_processing_id()
        
        # Validate PDF format and size
        if not validate_pdf(file_bytes):
            # Determine specific error
            if len(file_bytes) > MAX_FILE_SIZE:
                print(f"[ERROR] [{processing_id}] File exceeds 5 MB limit: {len(file_bytes)} bytes")
                return create_error_response(413, "File exceeds 5 MB limit", processing_id)
            else:
                print(f"[ERROR] [{processing_id}] Invalid file format")
                return create_error_response(400, "Invalid file format", processing_id)
        
        print(f"[INFO] [{processing_id}] Processing upload for file: {filename}, size: {len(file_bytes)} bytes")
        
        # Upload to S3
        try:
            s3_key = upload_to_s3_uploads(file_bytes, processing_id, filename)
        except Exception as e:
            print(f"[ERROR] [{processing_id}] S3 upload failed: {str(e)}")
            return create_error_response(500, "Failed to store file", processing_id)
        
        # Create initial metadata record
        try:
            create_initial_metadata(processing_id, filename, len(file_bytes), s3_key)
        except Exception as e:
            print(f"[ERROR] [{processing_id}] DynamoDB write failed: {str(e)}")
            return create_error_response(500, "Failed to create metadata record", processing_id)
        
        # Return success response
        print(f"[INFO] [{processing_id}] Upload completed successfully")
        return create_success_response(processing_id)
        
    except Exception as e:
        # Handle unexpected errors
        error_msg = str(e)
        if processing_id:
            print(f"[ERROR] [{processing_id}] Unexpected error in upload handler: {error_msg}")
        else:
            print(f"[ERROR] Unexpected error in upload handler: {error_msg}")
        return create_error_response(500, "Internal server error", processing_id)


def parse_multipart_request(event: Dict[str, Any]) -> Tuple[Optional[bytes], Optional[str]]:
    """
    Parse multipart/form-data from API Gateway event
    
    Args:
        event: API Gateway event
        
    Returns:
        Tuple of (file_bytes, filename) or (None, None) if parsing fails
    """
    try:
        # Get body from event
        body = event.get('body', '')
        is_base64 = event.get('isBase64Encoded', False)
        
        # Decode if base64 encoded
        if is_base64:
            body = base64.b64decode(body)
        else:
            body = body.encode('utf-8') if isinstance(body, str) else body
        
        # Get content-type header to extract boundary
        headers = event.get('headers', {})
        content_type = headers.get('content-type') or headers.get('Content-Type', '')
        
        if 'multipart/form-data' not in content_type:
            print(f"[ERROR] Invalid content-type: {content_type}")
            return None, None
        
        # Extract boundary from content-type
        boundary = None
        for part in content_type.split(';'):
            if 'boundary=' in part:
                boundary = part.split('boundary=')[1].strip()
                break
        
        if not boundary:
            print(f"[ERROR] No boundary found in content-type")
            return None, None
        
        # Parse multipart data
        boundary_bytes = f'--{boundary}'.encode('utf-8')
        parts = body.split(boundary_bytes)
        
        for part in parts:
            if b'Content-Disposition' in part and b'filename=' in part:
                # Extract filename
                disposition_line = part.split(b'\r\n')[1].decode('utf-8', errors='ignore')
                filename = None
                for segment in disposition_line.split(';'):
                    if 'filename=' in segment:
                        filename = segment.split('filename=')[1].strip().strip('"')
                        break
                
                # Extract file content (after double CRLF)
                if b'\r\n\r\n' in part:
                    file_content = part.split(b'\r\n\r\n', 1)[1]
                    # Remove trailing CRLF
                    if file_content.endswith(b'\r\n'):
                        file_content = file_content[:-2]
                    
                    return file_content, filename
        
        return None, None
        
    except Exception as e:
        print(f"[ERROR] Failed to parse multipart request: {str(e)}")
        return None, None


def create_success_response(processing_id: str) -> Dict[str, Any]:
    """
    Create successful API Gateway response (202 Accepted)
    
    Args:
        processing_id: Processing identifier to return to client
        
    Returns:
        API Gateway response dictionary
    """
    return {
        'statusCode': 202,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
            'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
        },
        'body': json.dumps({
            'processing_id': processing_id,
            'message': 'Upload accepted, processing started'
        })
    }


def create_error_response(status_code: int, error_message: str, processing_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Create error API Gateway response
    
    Args:
        status_code: HTTP status code (400, 413, 500)
        error_message: Human-readable error message (no internal details)
        processing_id: Optional processing identifier for traceability
        
    Returns:
        API Gateway response dictionary
    """
    body = {'error': error_message}
    if processing_id:
        body['processing_id'] = processing_id
    
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
            'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
        },
        'body': json.dumps(body)
    }


def handle_metadata_query(event: Dict[str, Any]) -> Dict[str, Any]:
    """
    Handle metadata query requests
    """
    try:
        # Query all metadata records
        metadata_records = query_all_metadata()
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
            },
            'body': json.dumps({'items': metadata_records})
        }
        
    except Exception as e:
        print(f"[ERROR] Failed to retrieve metadata: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
            },
            'body': json.dumps({'error': 'Failed to retrieve metadata'})
        }
