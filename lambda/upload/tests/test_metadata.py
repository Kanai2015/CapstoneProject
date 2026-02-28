"""
Unit tests for DynamoDB metadata operations
"""

import pytest
import json
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock
from handler import create_initial_metadata, query_all_metadata


class TestCreateInitialMetadata:
    """Test suite for create_initial_metadata function"""
    
    @patch('handler._get_dynamodb_resource')
    def test_create_metadata_with_valid_inputs(self, mock_get_dynamodb):
        """Test metadata creation with valid inputs"""
        # Arrange
        mock_dynamodb = Mock()
        mock_table = Mock()
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb.return_value = mock_dynamodb
        
        processing_id = "test-uuid-123"
        filename = "invoice.pdf"
        file_size = 1024
        s3_key = "2024-01-15/test-uuid-123/invoice.pdf"
        
        # Act
        create_initial_metadata(processing_id, filename, file_size, s3_key)
        
        # Assert
        mock_dynamodb.Table.assert_called_once_with('PDF_Metadata_Table')
        mock_table.put_item.assert_called_once()
        
        # Verify the item structure
        call_args = mock_table.put_item.call_args
        item = call_args.kwargs['Item']
        
        assert item['processing_id'] == processing_id
        assert item['original_filename'] == filename
        assert item['file_size_bytes'] == file_size
        assert item['s3_upload_key'] == s3_key
        assert item['status'] == 'processing'
        assert item['output_count'] == 0
        assert item['s3_output_prefix'] == ''
        assert 'processing_timestamp' in item
        # Verify ISO 8601 format (ends with Z)
        assert item['processing_timestamp'].endswith('Z')
    
    @patch('handler._get_dynamodb_resource')
    def test_create_metadata_dynamodb_failure(self, mock_get_dynamodb):
        """Test error handling for DynamoDB failures"""
        # Arrange
        mock_dynamodb = Mock()
        mock_table = Mock()
        mock_table.put_item.side_effect = Exception("DynamoDB error")
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb.return_value = mock_dynamodb
        
        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            create_initial_metadata("test-id", "test.pdf", 1024, "key")
        
        assert "DynamoDB write failed" in str(exc_info.value)


class TestQueryAllMetadata:
    """Test suite for query_all_metadata function"""
    
    @patch('handler._get_dynamodb_resource')
    def test_query_with_empty_table(self, mock_get_dynamodb):
        """Test query with empty table"""
        # Arrange
        mock_dynamodb = Mock()
        mock_table = Mock()
        mock_table.scan.return_value = {'Items': []}
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb.return_value = mock_dynamodb
        
        # Act
        result = query_all_metadata()
        
        # Assert
        assert result == []
        mock_table.scan.assert_called_once()
    
    @patch('handler._get_dynamodb_resource')
    def test_query_with_multiple_records(self, mock_get_dynamodb):
        """Test query returns records sorted by timestamp descending"""
        # Arrange
        mock_dynamodb = Mock()
        mock_table = Mock()
        
        # Create test records with different timestamps
        records = [
            {
                'processing_id': 'id-1',
                'processing_timestamp': '2024-01-15T10:00:00Z',
                'original_filename': 'file1.pdf'
            },
            {
                'processing_id': 'id-2',
                'processing_timestamp': '2024-01-15T12:00:00Z',
                'original_filename': 'file2.pdf'
            },
            {
                'processing_id': 'id-3',
                'processing_timestamp': '2024-01-15T11:00:00Z',
                'original_filename': 'file3.pdf'
            }
        ]
        
        mock_table.scan.return_value = {'Items': records}
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb.return_value = mock_dynamodb
        
        # Act
        result = query_all_metadata()
        
        # Assert
        assert len(result) == 3
        # Verify sorted by timestamp descending (newest first)
        assert result[0]['processing_id'] == 'id-2'  # 12:00:00
        assert result[1]['processing_id'] == 'id-3'  # 11:00:00
        assert result[2]['processing_id'] == 'id-1'  # 10:00:00
    
    @patch('handler._get_dynamodb_resource')
    def test_query_with_pagination(self, mock_get_dynamodb):
        """Test query handles pagination correctly"""
        # Arrange
        mock_dynamodb = Mock()
        mock_table = Mock()
        
        # First page
        first_page = {
            'Items': [
                {'processing_id': 'id-1', 'processing_timestamp': '2024-01-15T10:00:00Z'}
            ],
            'LastEvaluatedKey': {'processing_id': 'id-1'}
        }
        
        # Second page
        second_page = {
            'Items': [
                {'processing_id': 'id-2', 'processing_timestamp': '2024-01-15T11:00:00Z'}
            ]
        }
        
        mock_table.scan.side_effect = [first_page, second_page]
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb.return_value = mock_dynamodb
        
        # Act
        result = query_all_metadata()
        
        # Assert
        assert len(result) == 2
        assert mock_table.scan.call_count == 2
    
    @patch('handler._get_dynamodb_resource')
    def test_query_dynamodb_failure(self, mock_get_dynamodb):
        """Test error handling for DynamoDB failures"""
        # Arrange
        mock_dynamodb = Mock()
        mock_table = Mock()
        mock_table.scan.side_effect = Exception("DynamoDB error")
        mock_dynamodb.Table.return_value = mock_table
        mock_get_dynamodb.return_value = mock_dynamodb
        
        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            query_all_metadata()
        
        assert "DynamoDB query failed" in str(exc_info.value)
