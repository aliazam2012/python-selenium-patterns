"""
Data Validation Tests
Tests input file parsing, validation, and error handling
"""

import pytest
import pandas as pd
import os
from unittest.mock import Mock, patch, MagicMock
import sys

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bots.bot_document_processor import DocumentProcessor


class TestDataValidation:
    """
    Test suite for data validation and input parsing.
    Demonstrates comprehensive input validation testing.
    """
    
    def test_parse_valid_excel_file(self, sample_excel_file, mock_driver):
        """
        TEST: Parse valid Excel file with all columns
        EXPECTED: Successfully parse all records
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            result = processor.parse_input_file(sample_excel_file, confirmation=False)
            
            # Assertions
            assert len(result) == 3, "Should parse 3 records"
            assert '1001' in result, "Should contain record 1001"
            assert result['1001'] == ['5001', '7001'], "Should parse order and treatment"
            assert result['1002'] == ['5002', '7002'], "Should parse all records correctly"
    
    def test_parse_minimal_excel_file(self, sample_excel_file_minimal, mock_driver):
        """
        TEST: Parse Excel file with only RECORD_ID column
        EXPECTED: Use default values for missing columns
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            result = processor.parse_input_file(sample_excel_file_minimal, confirmation=False)
            
            # Assertions
            assert len(result) == 3, "Should parse 3 records"
            assert result['2001'] == ['0', '0'], "Should use default values for missing columns"
            assert result['2002'] == ['0', '0'], "Should consistently use defaults"
    
    def test_parse_invalid_excel_file(self, sample_excel_file_invalid, mock_driver):
        """
        TEST: Parse Excel file with invalid/missing data
        EXPECTED: Skip invalid rows, parse valid ones
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            result = processor.parse_input_file(sample_excel_file_invalid, confirmation=True)
            
            # Assertions
            assert len(result) == 2, "Should skip row with missing RECORD_ID"
            assert '3001' in result, "Should parse valid record 3001"
            assert '3003' in result, "Should parse valid record 3003"
            
            # Verify warning was logged for skipped row
            processor.logger.warning.assert_called()
    
    def test_parse_missing_file(self, mock_driver):
        """
        TEST: Attempt to parse non-existent file
        EXPECTED: Raise FileNotFoundError
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            with pytest.raises(FileNotFoundError):
                processor.parse_input_file('nonexistent_file.xlsx', confirmation=False)
    
    def test_extract_record_id_from_filename_valid(self, mock_driver):
        """
        TEST: Extract record ID from valid filename
        EXPECTED: Return correct record ID
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            
            filename = "Record_1001_(1001).pdf"
            result = processor._extract_record_id_from_filename(filename)
            
            assert result == '1001', "Should extract record ID correctly"
    
    def test_extract_record_id_from_filename_invalid(self, mock_driver):
        """
        TEST: Extract record ID from invalid filename
        EXPECTED: Return empty string
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            
            filename = "invalid_filename.pdf"
            result = processor._extract_record_id_from_filename(filename)
            
            assert result == '', "Should return empty string for invalid format"
    
    def test_check_small_files(self, sample_pdf_files, mock_driver):
        """
        TEST: Detect files smaller than 10KB
        EXPECTED: Identify small files correctly
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            
            small_files = processor._check_small_files(sample_pdf_files)
            
            # Assertions
            assert len(small_files) == 1, "Should find 1 small file"
            assert small_files[0][0] == 'small_file.pdf', "Should identify correct file"
            assert small_files[0][1] < 10240, "File size should be < 10KB"
    
    def test_get_problematic_records(self, mock_driver):
        """
        TEST: Aggregate problematic records from various sources
        EXPECTED: Include skipped and small files, exclude generation failures
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            
            skipped = {'1001': '5001', '1002': '5002'}
            small_files = [('Record_(1003).pdf', 1024)]
            generation_failed = {'1004': '5004'}
            
            result = processor._get_problematic_records(
                skipped, small_files, generation_failed
            )
            
            # Assertions
            assert '1001' in result, "Should include skipped records"
            assert '1002' in result, "Should include all skipped records"
            assert '1003' in result, "Should include records with small files"
            assert '1004' not in result, "Should exclude generation failures"
    
    def test_data_types_conversion(self, temp_output_dir, mock_driver):
        """
        TEST: Handle different data types in Excel
        EXPECTED: Convert all to strings properly
        """
        # Create Excel with mixed types
        data = {
            'RECORD_ID': [1001, 1002.0, '1003'],  # int, float, string
            'ORDER': [5001, 5002.0, '5003']
        }
        df = pd.DataFrame(data)
        filepath = os.path.join(temp_output_dir, 'test_types.xlsx')
        df.to_excel(filepath, index=False)
        
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            result = processor.parse_input_file(filepath, confirmation=False)
            
            # Assertions - all should be strings
            assert result['1001'] == ['5001', '0'], "Should convert int to string"
            assert result['1002'] == ['5002', '0'], "Should convert float to string"
            assert result['1003'] == ['5003', '0'], "Should handle string correctly"
    
    def test_url_validation(self, mock_driver):
        """
        TEST: Validate if URL matches expected domains
        EXPECTED: Return True for valid domains, False otherwise
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            
            # Test valid URL
            assert processor.is_url_valid(
                'https://www.google.com/search',
                ['google.com', 'example.com']
            ) == True, "Should validate matching domain"
            
            # Test invalid URL
            assert processor.is_url_valid(
                'https://www.invalid.com',
                ['google.com', 'example.com']
            ) == False, "Should reject non-matching domain"


class TestInputFileFormats:
    """
    Test various input file formats and edge cases.
    """
    
    def test_empty_excel_file(self, temp_output_dir, mock_driver):
        """
        TEST: Parse empty Excel file
        EXPECTED: Return empty dictionary
        """
        # Create empty Excel
        df = pd.DataFrame(columns=['RECORD_ID'])
        filepath = os.path.join(temp_output_dir, 'test_empty.xlsx')
        df.to_excel(filepath, index=False)
        
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            result = processor.parse_input_file(filepath, confirmation=False)
            
            assert len(result) == 0, "Should return empty dict for empty file"
    
    def test_large_dataset(self, temp_output_dir, mock_driver):
        """
        TEST: Parse large Excel file (100 records)
        EXPECTED: Successfully parse all records
        """
        # Create large dataset
        data = {
            'RECORD_ID': range(1000, 1100),
            'ORDER': range(5000, 5100)
        }
        df = pd.DataFrame(data)
        filepath = os.path.join(temp_output_dir, 'test_large.xlsx')
        df.to_excel(filepath, index=False)
        
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            result = processor.parse_input_file(filepath, confirmation=False)
            
            assert len(result) == 100, "Should parse all 100 records"
            assert '1000' in result, "Should include first record"
            assert '1099' in result, "Should include last record"

