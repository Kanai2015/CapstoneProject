"""
Unit tests for Upload Lambda handler - error handling and API responses
"""

import pytest
import json
import base64
from unittest.mock import Mock, patch, MagicMock
from handler import (
    upload_handler,
    handle_upload,
    parse_multipart_request,
    create_success_response,
    create_error_response
)


class TestUploadHandler:
    """Test suite for main upload_handler function"""
    
    def test_options_request_returns_cors_headers(self):
        """Test OPTIONS request returns proper CORS headers"""
        # Arrange
        event = {
            'httpMethod': 'OPTIONS',
            'path': '/upload'
        }
        
        # Act
        response = upload_handler(event, None)
        
        # Assert
        assert response['statusCode'] == 200
        assert 'Access-Control-Allow-Origin' in response['headers']
        assert response['headers']['Access-Control-Allow-Origin'] == '*'
        assert 'Access-Control-Allow-Methods' in response['headers']
        assert 'Access-Control-Allow-Headers' in response['headers']
    
    @patch('handler.handle_upload')
    def test_post_upload_routes_to_handle_upload(self, mock_handle_upload):
        """Test POST /upload routes to handle_upload"""
        # Arrange
        event = {
            'httpMethod': 'POST',
            'path': '/upload',
            'body': 'test'
        }
        mock_handle_upload.return_value = {'statusCode': 202}
        
        # Act
        response = upload_handler(event, None)
        
        # Assert
        mock_handle_upload.assert_called_once_with(event)
        assert response['statusCode'] == 202
    
    @patch('handler.handle_metadata_query')
    def test_get_metadata_routes_to_handle_metadata_query(self, mock_handle_metadata):
        """Test GET /metadata routes to handle_metadata_query"""
        # Arrange
        event = {
            'httpMethod': 'GET',
            'path': '/metadata'
        }
        mock_handle_metadata.return_value = {'statusCode': 200}
        
        # Act
        response = upload_handler(event, None)
        
        # Assert
        mock_handle_metadata.assert_called_once_with(event)
        assert response['statusCode'] == 200
    
    def test_unknown_endpoint_returns_404(self):
        """Test unknown endpoint returns 404"""
        # Arrange
        event = {
            'httpMethod': 'GET',
            'path': '/unknown'
        }
        
        # Act
        response = upload_handler(event, None)
        
        # Assert
        assert response['statusCode'] == 404
        body = json.loads(response['body'])
        assert 'error' in body
        assert body['error'] == 'Endpoint not found'
    
    @patch('handler.handle_upload')
    def test_unexpected_error_returns_500(self, mock_handle_upload):
        """Test unexpected error returns 500"""
        # Arrange
        event = {
            'httpMethod': 'POST',
            'path': '/upload'
        }
        mock_handle_upload.side_effect = Exception("Unexpected error")
        
        # Act
        response = upload_handler(event, None)
        
        # Assert
        assert response['statusCode'] == 500
        body = json.loads(response['body'])
        assert body['error'] == 'Internal server error'


class TestHandleUpload:
    """Test suite for handle_upload function"""
    
    @patch('handler.create_initial_metadata')
    @patch('handler.upload_to_s3_uploads')
    @patch('handler.generate_processing_id')
    @patch('handler.parse_multipart_request')
    def test_successful_upload_returns_202(
        self, mock_parse, mock_gen_id, mock_s3_upload, mock_create_metadata
    ):
        """Test successful upload returns 202 with processing_id"""
        # Arrange
        pdf_bytes = b'%PDF-1.4\n%test content'
        filename = 'test.pdf'
        processing_id = 'test-uuid-123'
        
        mock_parse.return_value = (pdf_bytes, filename)
        mock_gen_id.return_value = processing_id
        mock_s3_upload.return_value = '2024-01-15/test-uuid-123/test.pdf'
        
        event = {'body': 'multipart data'}
        
        # Act
        response = handle_upload(event)
        
        # Assert
        assert response['statusCode'] == 202
        body = json.loads(response['body'])
        assert body['processing_id'] == processing_id
        assert body['message'] == 'Upload accepted, processing started'
        assert 'Access-Control-Allow-Origin' in response['headers']
    
    @patch('handler.parse_multipart_request')
    def test_missing_file_returns_400(self, mock_parse):
        """Test missing file in request returns 400"""
        # Arrange
        mock_parse.return_value = (None, None)
        event = {'body': 'invalid data'}
        
        # Act
        response = handle_upload(event)
        
        # Assert
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['error'] == 'Missing file in request'
    
    @patch('handler.generate_processing_id')
    @patch('handler.parse_multipart_request')
    def test_oversized_file_returns_413(self, mock_parse, mock_gen_id):
        """Test file exceeding 5 MB returns 413"""
        # Arrange
        # Create file larger than 5 MB
        large_pdf = b'%PDF-1.4\n' + b'x' * (6 * 1024 * 1024)
        mock_parse.return_value = (large_pdf, 'large.pdf')
        mock_gen_id.return_value = 'test-uuid'
        
        event = {'body': 'multipart data'}
        
        # Act
        response = handle_upload(event)
        
        # Assert
        assert response['statusCode'] == 413
        body = json.loads(response['body'])
        assert body['error'] == 'File exceeds 5 MB limit'
        assert body['processing_id'] == 'test-uuid'
    
    @patch('handler.generate_processing_id')
    @patch('handler.parse_multipart_request')
    def test_invalid_file_format_returns_400(self, mock_parse, mock_gen_id):
        """Test non-PDF file returns 400"""
        # Arrange
        non_pdf = b'This is not a PDF file'
        mock_parse.return_value = (non_pdf, 'test.txt')
        mock_gen_id.return_value = 'test-uuid'
        
        event = {'body': 'multipart data'}
        
        # Act
        response = handle_upload(event)
        
        # Assert
        assert response['statusCode'] == 400
        body = json.loads(response['body'])
        assert body['error'] == 'Invalid file format'
        assert body['processing_id'] == 'test-uuid'
    
    @patch('handler.upload_to_s3_uploads')
    @patch('handler.generate_processing_id')
    @patch('handler.parse_multipart_request')
    def test_s3_upload_failure_returns_500(
        self, mock_parse, mock_gen_id, mock_s3_upload
    ):
        """Test S3 upload failure returns 500"""
        # Arrange
        pdf_bytes = b'%PDF-1.4\n%test content'
        mock_parse.return_value = (pdf_bytes, 'test.pdf')
        mock_gen_id.return_value = 'test-uuid'
        mock_s3_upload.side_effect = Exception("S3 connection error")
        
        event = {'body': 'multipart data'}
        
        # Act
        response = handle_upload(event)
        
        # Assert
        assert response['statusCode'] == 500
        body = json.loads(response['body'])
        assert body['error'] == 'Failed to store file'
        assert body['processing_id'] == 'test-uuid'
    
    @patch('handler.create_initial_metadata')
    @patch('handler.upload_to_s3_uploads')
    @patch('handler.generate_processing_id')
    @patch('handler.parse_multipart_request')
    def test_dynamodb_write_failure_returns_500(
        self, mock_parse, mock_gen_id, mock_s3_upload, mock_create_metadata
    ):
        """Test DynamoDB write failure returns 500"""
        # Arrange
        pdf_bytes = b'%PDF-1.4\n%test content'
        mock_parse.return_value = (pdf_bytes, 'test.pdf')
        mock_gen_id.return_value = 'test-uuid'
        mock_s3_upload.return_value = 's3-key'
        mock_create_metadata.side_effect = Exception("DynamoDB error")
        
        event = {'body': 'multipart data'}
        
        # Act
        response = handle_upload(event)
        
        # Assert
        assert response['statusCode'] == 500
        body = json.loads(response['body'])
        assert body['error'] == 'Failed to create metadata record'
        assert body['processing_id'] == 'test-uuid'


class TestParseMultipartRequest:
    """Test suite for parse_multipart_request function"""
    
    def test_parse_valid_multipart_request(self):
        """Test parsing valid multipart/form-data request"""
        # Arrange
        boundary = 'boundary123'
        pdf_content = b'%PDF-1.4\ntest content'
        
        body = (
            f'--{boundary}\r\n'
            'Content-Disposition: form-data; name="file"; filename="test.pdf"\r\n'
            'Content-Type: application/pdf\r\n'
            '\r\n'
        ).encode('utf-8') + pdf_content + f'\r\n--{boundary}--\r\n'.encode('utf-8')
        
        event = {
            'body': body.decode('latin-1'),
            'isBase64Encoded': False,
            'headers': {
                'content-type': f'multipart/form-data; boundary={boundary}'
            }
        }
        
        # Act
        file_bytes, filename = parse_multipart_request(event)
        
        # Assert
        assert file_bytes == pdf_content
        assert filename == 'test.pdf'
    
    def test_parse_base64_encoded_request(self):
        """Test parsing base64 encoded multipart request"""
        # Arrange
        boundary = 'boundary123'
        pdf_content = b'%PDF-1.4\ntest'
        
        body = (
            f'--{boundary}\r\n'
            'Content-Disposition: form-data; name="file"; filename="test.pdf"\r\n'
            'Content-Type: application/pdf\r\n'
            '\r\n'
        ).encode('utf-8') + pdf_content + f'\r\n--{boundary}--\r\n'.encode('utf-8')
        
        event = {
            'body': base64.b64encode(body).decode('utf-8'),
            'isBase64Encoded': True,
            'headers': {
                'content-type': f'multipart/form-data; boundary={boundary}'
            }
        }
        
        # Act
        file_bytes, filename = parse_multipart_request(event)
        
        # Assert
        assert file_bytes == pdf_content
        assert filename == 'test.pdf'
    
    def test_parse_missing_boundary_returns_none(self):
        """Test parsing request without boundary returns None"""
        # Arrange
        event = {
            'body': 'some data',
            'isBase64Encoded': False,
            'headers': {
                'content-type': 'multipart/form-data'
            }
        }
        
        # Act
        file_bytes, filename = parse_multipart_request(event)
        
        # Assert
        assert file_bytes is None
        assert filename is None
    
    def test_parse_invalid_content_type_returns_none(self):
        """Test parsing request with invalid content-type returns None"""
        # Arrange
        event = {
            'body': 'some data',
            'isBase64Encoded': False,
            'headers': {
                'content-type': 'application/json'
            }
        }
        
        # Act
        file_bytes, filename = parse_multipart_request(event)
        
        # Assert
        assert file_bytes is None
        assert filename is None


class TestResponseHelpers:
    """Test suite for response helper functions"""
    
    def test_create_success_response(self):
        """Test create_success_response returns proper structure"""
        # Arrange
        processing_id = 'test-uuid-123'
        
        # Act
        response = create_success_response(processing_id)
        
        # Assert
        assert response['statusCode'] == 202
        assert 'Access-Control-Allow-Origin' in response['headers']
        assert response['headers']['Access-Control-Allow-Origin'] == '*'
        
        body = json.loads(response['body'])
        assert body['processing_id'] == processing_id
        assert body['message'] == 'Upload accepted, processing started'
    
    def test_create_error_response_without_processing_id(self):
        """Test create_error_response without processing_id"""
        # Arrange
        status_code = 400
        error_message = 'Invalid file format'
        
        # Act
        response = create_error_response(status_code, error_message)
        
        # Assert
        assert response['statusCode'] == 400
        assert 'Access-Control-Allow-Origin' in response['headers']
        
        body = json.loads(response['body'])
        assert body['error'] == error_message
        assert 'processing_id' not in body
    
    def test_create_error_response_with_processing_id(self):
        """Test create_error_response with processing_id"""
        # Arrange
        status_code = 500
        error_message = 'Failed to store file'
        processing_id = 'test-uuid-123'
        
        # Act
        response = create_error_response(status_code, error_message, processing_id)
        
        # Assert
        assert response['statusCode'] == 500
        
        body = json.loads(response['body'])
        assert body['error'] == error_message
        assert body['processing_id'] == processing_id
    
    def test_error_response_does_not_expose_internal_details(self):
        """Test error responses don't contain internal system details"""
        # Arrange
        error_message = 'Internal server error'
        
        # Act
        response = create_error_response(500, error_message)
        
        # Assert
        body = json.loads(response['body'])
        # Verify no stack traces, file paths, or connection strings
        assert 'traceback' not in body['error'].lower()
        assert '/' not in body['error']  # No file paths
        assert 'connection' not in body['error'].lower()
