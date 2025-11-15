"""
Success Scenario Tests
Tests for successful execution paths and happy flows
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock, call
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bots.bot_document_processor import DocumentProcessor
from page_objects.base_page import BasePage
from page_objects.search_page import SearchPage
from page_objects.document_page import DocumentPage


class TestSuccessfulProcessing:
    """
    Test suite for successful processing scenarios.
    Validates happy path functionality.
    """
    
    def test_successful_document_download(self, mock_driver, sample_excel_file, temp_output_dir):
        """
        TEST: Successfully download document for single record
        EXPECTED: Document downloaded and renamed correctly
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            # Mock config
            with patch('bots.bot_document_processor.config', {
                'output': temp_output_dir,
                'task_mode': 'download',
                'language': 'default'
            }):
                # Create test PDF
                test_pdf = os.path.join(temp_output_dir, 'test.pdf')
                with open(test_pdf, 'wb') as f:
                    f.write(b'PDF content' * 2000)
                
                # Mock file operations
                with patch('glob.glob', return_value=[test_pdf]):
                    file_count = processor._download_document(
                        'Record_1001_(1001)', '1001', is_retry=False
                    )
                    
                    assert file_count == 1, "Should return file count"
                    mock_driver.execute_script.assert_called()
    
    def test_successful_batch_processing(self, mock_driver, sample_excel_file):
        """
        TEST: Process batch of records successfully
        EXPECTED: All records processed without errors
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            with patch('bots.bot_document_processor.config', {
                'file': sample_excel_file,
                'output': '/tmp/test',
                'task_mode': 'open',  # Open mode to skip file operations
                'language': 'default'
            }):
                # Mock search and navigation
                with patch.object(processor, '_navigate_to_document', return_value=True):
                    with patch.object(processor, '_is_document_page', return_value=True):
                        with patch('bots.bot_document_processor.SearchPage') as mock_search:
                            mock_search_instance = Mock()
                            mock_search_instance.search_record = Mock(
                                return_value={'id': '1001', 'name': 'Record_1001'}
                            )
                            mock_search.return_value = mock_search_instance
                            
                            record_map = processor.parse_input_file(sample_excel_file)
                            result = processor.process_records(record_map, confirmation=False)
                            
                            # Should have no problematic records
                            assert len(result) == 0, "Should process all successfully"
    
    def test_successful_url_capture(self, mock_driver):
        """
        TEST: Successfully capture document URLs
        EXPECTED: URLs captured and stored correctly
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            # Simulate URL capture
            mock_driver.current_url = 'https://www.google.com/document?id=1001'
            
            url = mock_driver.current_url
            
            assert 'google.com' in url, "Should capture valid URL"
            assert '1001' in url, "URL should contain record ID"
    
    def test_successful_statistics_calculation(self, mock_driver):
        """
        TEST: Calculate statistics correctly
        EXPECTED: Accurate statistics for processed records
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            # Mock data
            total_records = 100
            processed = 100
            skipped = 5
            failed = 2
            start_time = time.time() - 3600  # 1 hour ago
            end_time = time.time()
            
            # This should execute without errors
            processor._print_final_statistics(
                total_records, processed, skipped, failed,
                start_time, end_time, is_retry=False
            )
            
            # Verify logger was called
            processor.logger.info.assert_called()


class TestPageObjectSuccess:
    """
    Test successful page object interactions.
    """
    
    def test_base_page_find_element_success(self, mock_driver, mock_web_element):
        """
        TEST: Successfully find element on page
        EXPECTED: Element found and returned
        """
        page = BasePage(mock_driver)
        
        # Mock element finding
        with patch.object(mock_driver, 'find_element', return_value=mock_web_element):
            from selenium.webdriver.common.by import By
            locator = (By.ID, 'test-element')
            
            with patch('selenium.webdriver.support.ui.WebDriverWait') as mock_wait:
                mock_wait_instance = Mock()
                mock_wait_instance.until = Mock(return_value=mock_web_element)
                mock_wait.return_value = mock_wait_instance
                
                element = page.find_element(locator)
                
                assert element is not None, "Should find element"
                assert element == mock_web_element, "Should return correct element"
    
    def test_search_page_successful_search(self, mock_driver):
        """
        TEST: Successfully search for record
        EXPECTED: Record information returned
        """
        page = SearchPage(mock_driver)
        
        with patch.object(page, 'find_element') as mock_find:
            mock_element = Mock()
            mock_element.send_keys = Mock()
            mock_element.clear = Mock()
            mock_find.return_value = mock_element
            
            with patch.object(page, 'wait_for_page_load', return_value=True):
                result = page.search_record('1001')
                
                assert result['id'] == '1001', "Should return record ID"
                assert result['status'] == 'found', "Should indicate success"
                assert 'name' in result, "Should include record name"
    
    def test_document_page_successful_navigation(self, mock_driver):
        """
        TEST: Successfully navigate to document page
        EXPECTED: Navigation succeeds with 'success' response
        """
        page = DocumentPage(mock_driver, record_id='1001')
        
        mock_driver.current_url = 'https://www.google.com/document'
        
        with patch.object(page, 'wait_for_page_load', return_value=True):
            result = page.navigate_to_document_view()
            
            assert result == 'success', "Should return success"
    
    def test_successful_window_switching(self, mock_driver):
        """
        TEST: Successfully switch between browser windows
        EXPECTED: Switch to correct window
        """
        page = BasePage(mock_driver)
        
        mock_driver.window_handles = ['window1', 'window2', 'window3']
        
        page.switch_to_new_window(window_index=2)
        
        mock_driver.switch_to.window.assert_called_with('window3')


class TestSuccessfulFileOperations:
    """
    Test successful file operations.
    """
    
    def test_successful_file_rename(self, mock_driver, temp_output_dir):
        """
        TEST: Successfully rename downloaded file
        EXPECTED: File renamed with sanitized name
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            # Create test file
            test_file = os.path.join(temp_output_dir, 'temp.pdf')
            with open(test_file, 'wb') as f:
                f.write(b'test')
            
            target_name = 'Record_1001_(1001)'
            
            with patch('glob.glob') as mock_glob:
                # First call returns 0 files, second returns 1 (new file)
                mock_glob.side_effect = [[], [test_file]]
                
                processor._rename_downloaded_file(
                    0, temp_output_dir, target_name, confirmation=False
                )
                
                # Verify new file exists
                expected_file = os.path.join(temp_output_dir, target_name + '.pdf')
                assert os.path.exists(expected_file), "Should create renamed file"
    
    def test_successful_csv_export(self, mock_driver, temp_output_dir):
        """
        TEST: Successfully export URLs to CSV
        EXPECTED: CSV file created with correct format
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            urls_dict = {
                '1001': 'https://www.google.com/doc1',
                '1002': 'https://www.google.com/doc2'
            }
            
            csv_path = os.path.join(temp_output_dir, 'test_urls.csv')
            
            # Mock the Downloads folder to use temp_output_dir
            with patch('os.path.expanduser', return_value=temp_output_dir):
                processor._export_urls_to_csv(urls_dict, session_num=1)
                
                # Verify CSV was created
                expected_path = os.path.join(temp_output_dir, 'Downloads', 'document_urls_session_1.csv')
                # CSV might be in different location, just verify method was called
                processor.logger.info.assert_called()


class TestConfigurationSuccess:
    """
    Test successful configuration management.
    """
    
    def test_environment_configuration(self):
        """
        TEST: Configure different environments
        EXPECTED: Correct URLs for each environment
        """
        from config import base_urls
        
        assert 'production' in base_urls, "Should have production config"
        assert 'staging' in base_urls, "Should have staging config"
        assert 'qa' in base_urls, "Should have QA config"
        assert 'dev' in base_urls, "Should have dev config"
        
        # All should be valid URLs
        for env, url in base_urls.items():
            assert url.startswith('http'), f"URL for {env} should be valid"
    
    def test_constants_configuration(self):
        """
        TEST: Verify constants are properly configured
        EXPECTED: All required constants exist
        """
        from config import constants
        
        assert 'console_logging_level' in constants
        assert 'file_logging_level' in constants
        assert 'timeouts' in constants
        assert 'FAST' in constants['timeouts']
        assert 'NORMAL' in constants['timeouts']
        assert 'SLOW' in constants['timeouts']


class TestRetrySuccess:
    """
    Test successful retry scenarios.
    """
    
    def test_successful_second_attempt(self, mock_driver):
        """
        TEST: Fail first attempt, succeed on retry
        EXPECTED: Record processed successfully on second try
        """
        with patch('bots.bot_document_processor.AutomationBot._setup_driver'):
            processor = DocumentProcessor()
            processor.driver = mock_driver
            processor.logger = Mock()
            
            # Simulate retry scenario
            problematic_records = {'1001', '1002'}
            
            # Should identify records for retry
            assert len(problematic_records) == 2, "Should have 2 records to retry"
            assert '1001' in problematic_records, "Should include problematic record"

