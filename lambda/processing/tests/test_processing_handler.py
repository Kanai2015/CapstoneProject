"""
Unit tests for Processing Lambda handler
"""
import pytest
import json
from unittest.mock import Mock, patch, MagicMock
from io import BytesIO
from PyPDF2 import PdfReader, PdfWriter

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from handler import processing_handler, download_from_s3, detect_blank_pages, split_pdf, generate_output_filename, upload_to_s3_outputs, update_metadata


class TestProcessingHandler:
    """Tests for the main processing handler"""
    
    @patch('handler.update_metadata')
    @patch('handler.upload_to_s3_outputs')
    @patch('handler.generate_output_filename')
    @patch('handler.split_pdf')
    @patch('handler.detect_blank_pages')
    @patch('handler.download_from_s3')
    def test_processing_handler_complete_flow(self, mock_download, mock_detect, mock_split, 
                                              mock_generate_filename, mock_upload, mock_update_metadata):
        """Test complete processing flow with all steps"""
        # Setup mocks
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        c.drawString(100, 750, "Test")
        c.showPage()
        c.save()
        buffer.seek(0)
        
        mock_download.return_value = buffer.getvalue()
        mock_detect.return_value = []
        mock_split.return_value = [b'pdf1', b'pdf2']
        mock_generate_filename.side_effect = ['output_part_1.pdf', 'output_part_2.pdf']
        mock_upload.side_effect = ['2024-01-15/test-uuid/output_part_1.pdf', 
                                   '2024-01-15/test-uuid/output_part_2.pdf']
        
        event = {
            'Records': [
                {
                    's3': {
                        'bucket': {'name': 'test-bucket'},
                        'object': {'key': '2024-01-15/test-uuid/invoice.pdf'}
                    }
                }
            ]
        }
        context = Mock()
        
        result = processing_handler(event, context)
        
        assert result['statusCode'] == 200
        body = json.loads(result['body'])
        assert body['processing_id'] == 'test-uuid'
        assert body['output_count'] == 2
        
        # Verify all steps were called
        mock_download.assert_called_once()
        mock_detect.assert_called_once()
        mock_split.assert_called_once()
        assert mock_generate_filename.call_count == 2
        assert mock_upload.call_count == 2
        mock_update_metadata.assert_called_once_with('test-uuid', 2, '2024-01-15/test-uuid/', 'completed')
    
    @patch('handler.update_metadata')
    @patch('handler.download_from_s3')
    def test_processing_handler_s3_download_error(self, mock_download, mock_update_metadata):
        """Test error handling when S3 download fails"""
        mock_download.side_effect = Exception("S3 download error")
        
        event = {
            'Records': [
                {
                    's3': {
                        'bucket': {'name': 'test-bucket'},
                        'object': {'key': '2024-01-15/test-uuid/invoice.pdf'}
                    }
                }
            ]
        }
        context = Mock()
        
        result = processing_handler(event, context)
        
        assert result['statusCode'] == 500
        body = json.loads(result['body'])
        assert 'error' in body
        assert body['processing_id'] == 'test-uuid'
        
        # Verify metadata was updated to failed
        mock_update_metadata.assert_called_once_with('test-uuid', 0, '', 'failed')
    
    @patch('handler.update_metadata')
    @patch('handler.detect_blank_pages')
    @patch('handler.download_from_s3')
    def test_processing_handler_pdf_parsing_error(self, mock_download, mock_detect, mock_update_metadata):
        """Test error handling when PDF parsing fails"""
        mock_download.return_value = b'invalid pdf content'
        
        event = {
            'Records': [
                {
                    's3': {
                        'bucket': {'name': 'test-bucket'},
                        'object': {'key': '2024-01-15/test-uuid/invoice.pdf'}
                    }
                }
            ]
        }
        context = Mock()
        
        result = processing_handler(event, context)
        
        assert result['statusCode'] == 500
        body = json.loads(result['body'])
        assert 'error' in body
        
        # Verify metadata was updated to failed
        mock_update_metadata.assert_called_once_with('test-uuid', 0, '', 'failed')
    
    @patch('handler.update_metadata')
    @patch('handler.upload_to_s3_outputs')
    @patch('handler.generate_output_filename')
    @patch('handler.split_pdf')
    @patch('handler.detect_blank_pages')
    @patch('handler.download_from_s3')
    def test_processing_handler_s3_upload_error(self, mock_download, mock_detect, mock_split,
                                                mock_generate_filename, mock_upload, mock_update_metadata):
        """Test error handling when S3 upload fails"""
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        c.drawString(100, 750, "Test")
        c.showPage()
        c.save()
        buffer.seek(0)
        
        mock_download.return_value = buffer.getvalue()
        mock_detect.return_value = []
        mock_split.return_value = [b'pdf1']
        mock_generate_filename.return_value = 'output_part_1.pdf'
        mock_upload.side_effect = Exception("S3 upload error")
        
        event = {
            'Records': [
                {
                    's3': {
                        'bucket': {'name': 'test-bucket'},
                        'object': {'key': '2024-01-15/test-uuid/invoice.pdf'}
                    }
                }
            ]
        }
        context = Mock()
        
        result = processing_handler(event, context)
        
        assert result['statusCode'] == 500
        
        # Verify metadata was updated to failed
        mock_update_metadata.assert_called_once_with('test-uuid', 0, '', 'failed')
    
    def test_processing_handler_parses_s3_event(self):
        """Test that handler correctly parses S3 event structure"""
        event = {
            'Records': [
                {
                    's3': {
                        'bucket': {'name': 'test-bucket'},
                        'object': {'key': '2024-01-15/test-uuid-123/invoice.pdf'}
                    }
                }
            ]
        }
        context = Mock()
        
        # This will fail at download step, but we're just testing event parsing
        with patch('handler.download_from_s3') as mock_download:
            mock_download.side_effect = Exception("Test error")
            with patch('handler.update_metadata'):
                result = processing_handler(event, context)
                
                # Verify processing_id was extracted correctly
                assert result['statusCode'] == 500
                body = json.loads(result['body'])
                assert body['processing_id'] == 'test-uuid-123'
    
    def test_processing_handler_invalid_event_no_records(self):
        """Test handler handles error when event has no records"""
        event = {}
        context = Mock()
        
        result = processing_handler(event, context)
        
        assert result['statusCode'] == 500
        body = json.loads(result['body'])
        assert 'error' in body
    
    def test_processing_handler_invalid_key_format(self):
        """Test handler handles error when S3 key format is invalid"""
        event = {
            'Records': [
                {
                    's3': {
                        'bucket': {'name': 'test-bucket'},
                        'object': {'key': 'invalid-key'}
                    }
                }
            ]
        }
        context = Mock()
        
        result = processing_handler(event, context)
        
        assert result['statusCode'] == 500
        body = json.loads(result['body'])
        assert 'error' in body


class TestDownloadFromS3:
    """Tests for S3 download functionality"""
    
    @patch('handler.get_s3_client')
    def test_download_from_s3_success(self, mock_get_s3_client):
        """Test successful download from S3"""
        mock_s3_client = Mock()
        mock_response = {
            'Body': BytesIO(b'test pdf content')
        }
        mock_s3_client.get_object.return_value = mock_response
        mock_get_s3_client.return_value = mock_s3_client
        
        result = download_from_s3('test-bucket', 'test-key', 'test-id-123')
        
        assert result == b'test pdf content'
        mock_s3_client.get_object.assert_called_once_with(
            Bucket='test-bucket',
            Key='test-key'
        )
    
    @patch('handler.get_s3_client')
    def test_download_from_s3_failure(self, mock_get_s3_client):
        """Test download failure handling"""
        mock_s3_client = Mock()
        mock_s3_client.get_object.side_effect = Exception("S3 error")
        mock_get_s3_client.return_value = mock_s3_client
        
        with pytest.raises(Exception, match="S3 download error"):
            download_from_s3('test-bucket', 'test-key', 'test-id-123')


class TestDetectBlankPages:
    """Tests for blank page detection"""
    
    def create_pdf_with_pages(self, page_contents):
        """
        Helper to create a PDF with specified page contents
        
        Args:
            page_contents: List of dicts with 'text' key
        """
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        
        for page in page_contents:
            if page.get('text'):
                c.drawString(100, 750, page['text'])
            c.showPage()
        
        c.save()
        buffer.seek(0)
        return PdfReader(buffer)
    
    def test_detect_blank_pages_with_blank_page(self):
        """Test detection of a blank page"""
        pdf = self.create_pdf_with_pages([
            {'text': 'Page 1 content'},
            {'text': ''},  # Blank page
            {'text': 'Page 3 content'}
        ])
        
        blank_pages = detect_blank_pages(pdf, 'test-id-123')
        
        assert 1 in blank_pages
        assert len(blank_pages) == 1
    
    def test_detect_blank_pages_no_blank_pages(self):
        """Test when PDF has no blank pages"""
        pdf = self.create_pdf_with_pages([
            {'text': 'Page 1'},
            {'text': 'Page 2'},
            {'text': 'Page 3'}
        ])
        
        blank_pages = detect_blank_pages(pdf, 'test-id-123')
        
        assert len(blank_pages) == 0
    
    def test_detect_blank_pages_all_blank(self):
        """Test when all pages are blank"""
        pdf = self.create_pdf_with_pages([
            {'text': ''},
            {'text': ''},
            {'text': ''}
        ])
        
        blank_pages = detect_blank_pages(pdf, 'test-id-123')
        
        assert len(blank_pages) == 3
        assert blank_pages == [0, 1, 2]


class TestSplitPdf:
    """Tests for PDF splitting functionality"""
    
    def create_pdf_with_pages(self, page_contents):
        """
        Helper to create a PDF with specified page contents
        
        Args:
            page_contents: List of dicts with 'text' key
        """
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        
        for page in page_contents:
            if page.get('text'):
                c.drawString(100, 750, page['text'])
            c.showPage()
        
        c.save()
        buffer.seek(0)
        return PdfReader(buffer)
    
    def test_split_pdf_no_blank_pages(self):
        """Test that PDF with no blank pages returns single output"""
        pdf = self.create_pdf_with_pages([
            {'text': 'Page 1'},
            {'text': 'Page 2'},
            {'text': 'Page 3'}
        ])
        
        outputs = split_pdf(pdf, blank_pages=[], processing_id='test-id-123')
        
        assert len(outputs) == 1
        # Verify the output is a valid PDF with 3 pages
        output_pdf = PdfReader(BytesIO(outputs[0]))
        assert len(output_pdf.pages) == 3
    
    def test_split_pdf_with_blank_pages(self):
        """Test splitting PDF at blank page boundaries"""
        pdf = self.create_pdf_with_pages([
            {'text': 'Invoice 1 Page 1'},
            {'text': 'Invoice 1 Page 2'},
            {'text': ''},  # Blank page at index 2
            {'text': 'Invoice 2 Page 1'},
            {'text': ''},  # Blank page at index 4
            {'text': 'Invoice 3 Page 1'}
        ])
        
        outputs = split_pdf(pdf, blank_pages=[2, 4], processing_id='test-id-123')
        
        # Should create 3 separate PDFs
        assert len(outputs) == 3
        
        # Verify each output PDF
        pdf1 = PdfReader(BytesIO(outputs[0]))
        assert len(pdf1.pages) == 2  # Pages 0, 1
        
        pdf2 = PdfReader(BytesIO(outputs[1]))
        assert len(pdf2.pages) == 1  # Page 3
        
        pdf3 = PdfReader(BytesIO(outputs[2]))
        assert len(pdf3.pages) == 1  # Page 5
    
    def test_split_pdf_blank_pages_excluded(self):
        """Test that blank pages are excluded from output"""
        pdf = self.create_pdf_with_pages([
            {'text': 'Content Page 1'},
            {'text': ''},  # Blank
            {'text': 'Content Page 2'}
        ])
        
        outputs = split_pdf(pdf, blank_pages=[1], processing_id='test-id-123')
        
        # Should create 2 PDFs, each with 1 page (blank page excluded)
        assert len(outputs) == 2
        
        pdf1 = PdfReader(BytesIO(outputs[0]))
        assert len(pdf1.pages) == 1
        
        pdf2 = PdfReader(BytesIO(outputs[1]))
        assert len(pdf2.pages) == 1
    
    def test_split_pdf_all_blank_pages(self):
        """Test PDF with only blank pages"""
        pdf = self.create_pdf_with_pages([
            {'text': ''},
            {'text': ''},
            {'text': ''}
        ])
        
        outputs = split_pdf(pdf, blank_pages=[0, 1, 2], processing_id='test-id-123')
        
        # Should return empty list (no content pages)
        assert len(outputs) == 0
    
    def test_split_pdf_single_page(self):
        """Test single-page PDF with no blank pages"""
        pdf = self.create_pdf_with_pages([
            {'text': 'Single page content'}
        ])
        
        outputs = split_pdf(pdf, blank_pages=[], processing_id='test-id-123')
        
        assert len(outputs) == 1
        output_pdf = PdfReader(BytesIO(outputs[0]))
        assert len(output_pdf.pages) == 1


class TestGenerateOutputFilename:
    """Tests for output filename generation"""
    
    def test_generate_output_filename_with_pdf_extension(self):
        """Test filename generation when original has .pdf extension"""
        filename = generate_output_filename('invoice.pdf', 1, 'test-id-123')
        assert filename == 'invoice_part_1.pdf'
    
    def test_generate_output_filename_without_extension(self):
        """Test filename generation when original has no extension"""
        filename = generate_output_filename('invoice', 2, 'test-id-123')
        assert filename == 'invoice_part_2.pdf'
    
    def test_generate_output_filename_multiple_parts(self):
        """Test filename generation for multiple parts"""
        filename1 = generate_output_filename('document.pdf', 1, 'test-id-123')
        filename2 = generate_output_filename('document.pdf', 2, 'test-id-123')
        filename3 = generate_output_filename('document.pdf', 3, 'test-id-123')
        
        assert filename1 == 'document_part_1.pdf'
        assert filename2 == 'document_part_2.pdf'
        assert filename3 == 'document_part_3.pdf'
    
    def test_generate_output_filename_case_insensitive(self):
        """Test that .PDF extension (uppercase) is handled"""
        filename = generate_output_filename('INVOICE.PDF', 1, 'test-id-123')
        assert filename == 'INVOICE_part_1.pdf'


class TestUploadToS3Outputs:
    """Tests for S3 output upload functionality"""
    
    @patch('handler.get_s3_client')
    @patch('handler.datetime')
    def test_upload_to_s3_outputs_success(self, mock_datetime, mock_get_s3_client):
        """Test successful upload to S3 outputs bucket"""
        # Mock datetime to return fixed date
        mock_datetime.now.return_value.strftime.return_value = '2024-01-15'
        
        mock_s3_client = Mock()
        mock_get_s3_client.return_value = mock_s3_client
        
        file_bytes = b'test pdf content'
        processing_id = 'test-uuid-123'
        filename = 'invoice_part_1.pdf'
        
        result = upload_to_s3_outputs(file_bytes, processing_id, filename)
        
        # Verify S3 key format
        expected_key = '2024-01-15/test-uuid-123/invoice_part_1.pdf'
        assert result == expected_key
        
        # Verify S3 put_object was called with correct parameters
        mock_s3_client.put_object.assert_called_once_with(
            Bucket='pdf-splitter-outputs',
            Key=expected_key,
            Body=file_bytes,
            ContentType='application/pdf'
        )
    
    @patch('handler.get_s3_client')
    @patch('handler.datetime')
    def test_upload_to_s3_outputs_failure(self, mock_datetime, mock_get_s3_client):
        """Test upload failure handling"""
        mock_datetime.now.return_value.strftime.return_value = '2024-01-15'
        
        mock_s3_client = Mock()
        mock_s3_client.put_object.side_effect = Exception("S3 error")
        mock_get_s3_client.return_value = mock_s3_client
        
        with pytest.raises(Exception, match="S3 upload error"):
            upload_to_s3_outputs(b'test', 'test-id', 'test.pdf')


class TestUpdateMetadata:
    """Tests for metadata update functionality"""
    
    @patch('handler.get_dynamodb_resource')
    def test_update_metadata_success(self, mock_get_dynamodb_resource):
        """Test successful metadata update"""
        mock_table = Mock()
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb_resource.return_value = mock_dynamodb
        
        processing_id = 'test-uuid-123'
        output_count = 3
        s3_output_prefix = '2024-01-15/test-uuid-123/'
        status = 'completed'
        
        update_metadata(processing_id, output_count, s3_output_prefix, status)
        
        # Verify DynamoDB update_item was called with correct parameters
        mock_table.update_item.assert_called_once()
        call_args = mock_table.update_item.call_args
        
        assert call_args[1]['Key'] == {'processing_id': processing_id}
        assert call_args[1]['ExpressionAttributeValues'][':count'] == output_count
        assert call_args[1]['ExpressionAttributeValues'][':prefix'] == s3_output_prefix
        assert call_args[1]['ExpressionAttributeValues'][':status'] == status
    
    @patch('handler.get_dynamodb_resource')
    def test_update_metadata_failed_status(self, mock_get_dynamodb_resource):
        """Test metadata update with failed status"""
        mock_table = Mock()
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb_resource.return_value = mock_dynamodb
        
        update_metadata('test-id', 0, '', 'failed')
        
        call_args = mock_table.update_item.call_args
        assert call_args[1]['ExpressionAttributeValues'][':status'] == 'failed'
    
    @patch('handler.get_dynamodb_resource')
    def test_update_metadata_failure(self, mock_get_dynamodb_resource):
        """Test metadata update failure handling"""
        mock_table = Mock()
        mock_table.update_item.side_effect = Exception("DynamoDB error")
        mock_dynamodb = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb_resource.return_value = mock_dynamodb
        
        with pytest.raises(Exception, match="DynamoDB update error"):
            update_metadata('test-id', 1, 'prefix/', 'completed')
