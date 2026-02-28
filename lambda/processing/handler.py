# Processing Lambda Handler
# This Lambda function handles PDF splitting triggered by S3 events

import json
import boto3
import os
from datetime import datetime
from typing import Dict, Any, List
from PyPDF2 import PdfReader, PdfWriter
import io
import logging

# Configure structured logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# AWS clients - will be initialized lazily
s3_client = None
dynamodb = None

# Environment variables (set in Lambda configuration)
UPLOADS_BUCKET = os.environ.get('UPLOADS_BUCKET', 'pdf-splitter-uploads')
OUTPUTS_BUCKET = os.environ.get('OUTPUTS_BUCKET', 'pdf-splitter-outputs')
METADATA_TABLE = os.environ.get('METADATA_TABLE', 'PDF_Metadata_Table')


def log_message(level: str, processing_id: str, message: str) -> None:
    """
    Log a message with structured format: [{level}] [{processing_id}] {message}
    
    Args:
        level: Log level (INFO, ERROR, WARNING)
        processing_id: Unique processing identifier
        message: Log message
    """
    formatted_message = f"[{level}] [{processing_id}] {message}"
    
    if level == "ERROR":
        logger.error(formatted_message)
    elif level == "WARNING":
        logger.warning(formatted_message)
    else:
        logger.info(formatted_message)


def get_s3_client():
    """Get or create S3 client"""
    global s3_client
    if s3_client is None:
        s3_client = boto3.client('s3')
    return s3_client


def get_dynamodb_resource():
    """Get or create DynamoDB resource"""
    global dynamodb
    if dynamodb is None:
        dynamodb = boto3.resource('dynamodb')
    return dynamodb


def download_from_s3(bucket: str, key: str, processing_id: str = "unknown") -> bytes:
    """
    Download a file from S3
    
    Args:
        bucket: S3 bucket name
        key: S3 object key
        processing_id: Unique processing identifier for logging
        
    Returns:
        File contents as bytes
        
    Raises:
        Exception: If download fails
    """
    try:
        log_message("INFO", processing_id, f"Downloading from S3: s3://{bucket}/{key}")
        client = get_s3_client()
        response = client.get_object(Bucket=bucket, Key=key)
        file_bytes = response['Body'].read()
        log_message("INFO", processing_id, f"Successfully downloaded {len(file_bytes)} bytes from S3")
        return file_bytes
    except Exception as e:
        error_msg = f"S3 download error: {str(e)}"
        log_message("ERROR", processing_id, error_msg)
        raise Exception(error_msg)


def detect_blank_pages(pdf_document: PdfReader, processing_id: str = "unknown") -> List[int]:
    """
    Detect blank pages in a PDF document
    
    A page is considered blank if:
    - It contains no text content
    - It contains no visible images
    - It contains only whitespace characters
    
    Args:
        pdf_document: PyPDF2 PdfReader object
        processing_id: Unique processing identifier for logging
        
    Returns:
        List of page numbers (0-indexed) that are blank
    """
    blank_pages = []
    
    log_message("INFO", processing_id, f"Starting blank page detection for {len(pdf_document.pages)} pages")
    
    for page_num in range(len(pdf_document.pages)):
        page = pdf_document.pages[page_num]
        
        # Extract text from the page
        text = page.extract_text()
        
        # Check if page has no text or only whitespace
        has_text = text and text.strip()
        
        # Check if page has images
        # In PyPDF2, images are stored in the page's resources under /XObject
        has_images = False
        if '/XObject' in page.get('/Resources', {}):
            xobject = page['/Resources']['/XObject'].get_object()
            for obj in xobject:
                if xobject[obj]['/Subtype'] == '/Image':
                    has_images = True
                    break
        
        # Page is blank if it has no text and no images
        if not has_text and not has_images:
            blank_pages.append(page_num)
            log_message("INFO", processing_id, f"Detected blank page at index {page_num}")
    
    log_message("INFO", processing_id, f"Blank page detection complete: {len(blank_pages)} blank pages found")
    return blank_pages


def split_pdf(pdf_document: PdfReader, blank_pages: List[int], processing_id: str = "unknown") -> List[bytes]:
    """
    Split a PDF document at blank page boundaries
    
    Blank pages are used as split points and are excluded from the output.
    If there are no blank pages, returns the entire document as a single PDF.
    
    Args:
        pdf_document: PyPDF2 PdfReader object
        blank_pages: List of page numbers (0-indexed) that are blank
        processing_id: Unique processing identifier for logging
        
    Returns:
        List of PDF byte streams (one per split document)
    """
    total_pages = len(pdf_document.pages)
    
    log_message("INFO", processing_id, f"Starting PDF split: {total_pages} total pages, {len(blank_pages)} blank pages")
    
    # If no blank pages, return entire document as single PDF
    if not blank_pages:
        log_message("INFO", processing_id, "No blank pages found, returning entire document as single PDF")
        writer = PdfWriter()
        for page_num in range(total_pages):
            writer.add_page(pdf_document.pages[page_num])
        
        output = io.BytesIO()
        writer.write(output)
        output.seek(0)
        return [output.getvalue()]
    
    # Create a set for faster lookup
    blank_page_set = set(blank_pages)
    
    # Split the PDF at blank page boundaries
    output_pdfs = []
    current_writer = PdfWriter()
    pages_in_current_section = 0
    
    for page_num in range(total_pages):
        if page_num in blank_page_set:
            # This is a blank page - it's a split point
            # Save current section if it has pages
            if pages_in_current_section > 0:
                output = io.BytesIO()
                current_writer.write(output)
                output.seek(0)
                output_pdfs.append(output.getvalue())
                log_message("INFO", processing_id, f"Created split PDF #{len(output_pdfs)} with {pages_in_current_section} pages")
                
                # Start new section
                current_writer = PdfWriter()
                pages_in_current_section = 0
            # Skip the blank page (don't add it to any output)
        else:
            # This is a content page - add it to current section
            current_writer.add_page(pdf_document.pages[page_num])
            pages_in_current_section += 1
    
    # Save the last section if it has pages
    if pages_in_current_section > 0:
        output = io.BytesIO()
        current_writer.write(output)
        output.seek(0)
        output_pdfs.append(output.getvalue())
        log_message("INFO", processing_id, f"Created final split PDF #{len(output_pdfs)} with {pages_in_current_section} pages")
    
    log_message("INFO", processing_id, f"PDF split complete: {len(output_pdfs)} output PDFs created")
    return output_pdfs


def generate_output_filename(original_name: str, part_number: int, processing_id: str = "unknown") -> str:
    """
    Generate output filename for split PDF parts
    
    Args:
        original_name: Original filename (may include .pdf extension)
        part_number: Sequential part number (1-indexed)
        processing_id: Unique processing identifier for logging
        
    Returns:
        Filename in format: {original_name}_part_{N}.pdf
    """
    # Remove .pdf extension if present
    if original_name.lower().endswith('.pdf'):
        base_name = original_name[:-4]
    else:
        base_name = original_name
    
    # Generate filename with part number
    output_filename = f"{base_name}_part_{part_number}.pdf"
    log_message("INFO", processing_id, f"Generated output filename: {output_filename}")
    
    return output_filename


def upload_to_s3_outputs(file_bytes: bytes, processing_id: str, filename: str) -> str:
    """
    Upload a split PDF file to S3 outputs bucket
    
    Args:
        file_bytes: PDF file contents as bytes
        processing_id: Unique processing identifier
        filename: Output filename
        
    Returns:
        S3 object key where the file was uploaded
        
    Raises:
        Exception: If upload fails
    """
    try:
        # Generate S3 key with folder structure: {YYYY-MM-DD}/{processing_id}/{filename}
        current_date = datetime.now().strftime('%Y-%m-%d')
        s3_key = f"{current_date}/{processing_id}/{filename}"
        
        log_message("INFO", processing_id, f"Uploading to S3: s3://{OUTPUTS_BUCKET}/{s3_key}")
        
        # Upload to S3 with content-type set to application/pdf
        client = get_s3_client()
        client.put_object(
            Bucket=OUTPUTS_BUCKET,
            Key=s3_key,
            Body=file_bytes,
            ContentType='application/pdf'
        )
        
        log_message("INFO", processing_id, f"Successfully uploaded {len(file_bytes)} bytes to S3")
        return s3_key
        
    except Exception as e:
        error_msg = f"S3 upload error: {str(e)}"
        log_message("ERROR", processing_id, error_msg)
        raise Exception(error_msg)


def update_metadata(processing_id: str, output_count: int, s3_output_prefix: str, status: str) -> None:
    """
    Update metadata record in DynamoDB with processing results
    
    Args:
        processing_id: Unique processing identifier
        output_count: Number of output PDFs generated
        s3_output_prefix: S3 folder path for output PDFs (e.g., "2024-01-15/uuid/")
        status: Processing status ("completed" or "failed")
        
    Raises:
        Exception: If DynamoDB update fails
    """
    try:
        log_message("INFO", processing_id, f"Updating metadata: output_count={output_count}, status={status}")
        
        # Get DynamoDB table
        dynamodb_resource = get_dynamodb_resource()
        table = dynamodb_resource.Table(METADATA_TABLE)
        
        # Update the metadata record
        table.update_item(
            Key={'processing_id': processing_id},
            UpdateExpression='SET output_count = :count, s3_output_prefix = :prefix, #status = :status',
            ExpressionAttributeNames={
                '#status': 'status'  # 'status' is a reserved word in DynamoDB
            },
            ExpressionAttributeValues={
                ':count': output_count,
                ':prefix': s3_output_prefix,
                ':status': status
            }
        )
        
        log_message("INFO", processing_id, "Successfully updated metadata in DynamoDB")
        
    except Exception as e:
        error_msg = f"DynamoDB update error: {str(e)}"
        log_message("ERROR", processing_id, error_msg)
        raise Exception(error_msg)

def processing_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main handler for Processing Lambda
    Triggered by S3 upload events
    
    Args:
        event: S3 event notification containing bucket and object key
        context: Lambda context object
        
    Returns:
        Dict with status and message
    """
    processing_id = "unknown"
    
    try:
        # Parse S3 event notification structure
        # S3 events contain a 'Records' array with event details
        if 'Records' not in event or len(event['Records']) == 0:
            raise ValueError("Invalid S3 event: No records found")
        
        # Extract bucket name and object key from the first record
        record = event['Records'][0]
        bucket_name = record['s3']['bucket']['name']
        object_key = record['s3']['object']['key']
        
        # Extract processing_id and filename from the object key
        # Key format: {YYYY-MM-DD}/{processing_id}/{filename}
        key_parts = object_key.split('/')
        if len(key_parts) < 3:
            raise ValueError(f"Invalid S3 key format: {object_key}")
        
        processing_id = key_parts[1]
        original_filename = key_parts[2]
        
        # Log S3 event received
        log_message("INFO", processing_id, f"S3 event received: s3://{bucket_name}/{object_key}")
        log_message("INFO", processing_id, "Starting PDF processing")
        
        # Step 1: Download PDF from S3
        try:
            pdf_bytes = download_from_s3(bucket_name, object_key, processing_id)
        except Exception as e:
            log_message("ERROR", processing_id, f"Failed to download PDF from S3: {str(e)}")
            update_metadata(processing_id, 0, "", "failed")
            raise
        
        # Step 2: Parse PDF and detect blank pages
        try:
            pdf_document = PdfReader(io.BytesIO(pdf_bytes))
            log_message("INFO", processing_id, f"PDF parsed successfully: {len(pdf_document.pages)} pages")
            
            blank_pages = detect_blank_pages(pdf_document, processing_id)
        except Exception as e:
            log_message("ERROR", processing_id, f"PDF parsing error: {str(e)}")
            update_metadata(processing_id, 0, "", "failed")
            raise
        
        # Step 3: Split PDF at blank page boundaries
        try:
            output_pdfs = split_pdf(pdf_document, blank_pages, processing_id)
        except Exception as e:
            log_message("ERROR", processing_id, f"PDF splitting error: {str(e)}")
            update_metadata(processing_id, 0, "", "failed")
            raise
        
        # Step 4: Upload output PDFs to S3
        output_keys = []
        try:
            for i, pdf_bytes in enumerate(output_pdfs, start=1):
                output_filename = generate_output_filename(original_filename, i, processing_id)
                s3_key = upload_to_s3_outputs(pdf_bytes, processing_id, output_filename)
                output_keys.append(s3_key)
        except Exception as e:
            log_message("ERROR", processing_id, f"Failed to upload output PDFs: {str(e)}")
            update_metadata(processing_id, 0, "", "failed")
            raise
        
        # Step 5: Update metadata with results
        try:
            # Extract S3 output prefix from first output key
            # Format: {YYYY-MM-DD}/{processing_id}/
            if output_keys:
                s3_output_prefix = '/'.join(output_keys[0].split('/')[:-1]) + '/'
            else:
                s3_output_prefix = ""
            
            update_metadata(processing_id, len(output_pdfs), s3_output_prefix, "completed")
            log_message("INFO", processing_id, f"Processing completed successfully: {len(output_pdfs)} output PDFs created")
        except Exception as e:
            log_message("ERROR", processing_id, f"Failed to update metadata: {str(e)}")
            # Even if metadata update fails, we've successfully processed the PDF
            # Log the error but don't fail the entire operation
            log_message("WARNING", processing_id, "Processing succeeded but metadata update failed")
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'message': 'Processing completed successfully',
                'processing_id': processing_id,
                'output_count': len(output_pdfs)
            })
        }
        
    except Exception as e:
        error_msg = f"Processing failed: {str(e)}"
        log_message("ERROR", processing_id, error_msg)
        
        # Return error response
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Internal processing error',
                'processing_id': processing_id
            })
        }
