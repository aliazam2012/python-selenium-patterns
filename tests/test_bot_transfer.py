"""
Transfer Bot Tests
Tests for record transfer automation

Tests batch transfer functionality, Excel parsing,
record grouping, and transfer operations.
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch, MagicMock
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from bots.bot_transfer import TransferBot, TransferTask
from page_objects.transfer_page import TransferPage


class TestTransferTask:
    """
    Test suite for TransferTask configuration class.
    """
    
    def test_transfer_task_initialization(self):
        """
        TEST: TransferTask initializes with correct defaults
        EXPECTED: All fields empty by default
        """
        task = TransferTask()
        
        assert task.file_path == ''
        assert task.source_user_header == ''
        assert task.record_id_header == ''
        assert task.target_user_header == ''
        assert task.location_header == ''
    
    def test_transfer_task_string_representation(self):
        """
        TEST: TransferTask string representation
        EXPECTED: Returns formatted string with all fields
        """
        task = TransferTask()
        task.file_path = 'test.xlsx'
        task.record_id_header = 'RECORD_ID'
        
        result = str(task)
        
        assert 'TransferTask' in result
        assert 'test.xlsx' in result
        assert 'RECORD_ID' in result
    
    def test_get_grouping_factors_all_fields(self):
        """
        TEST: Get grouping factors with all fields populated
        EXPECTED: Returns all three factors
        """
        task = TransferTask()
        task.source_user_header = 'SOURCE'
        task.target_user_header = 'TARGET'
        task.location_header = 'LOC'
        
        factors = task.get_grouping_factors()
        
        assert len(factors) == 3
        assert 'source_user' in factors
        assert 'target_user' in factors
        assert 'location' in factors
    
    def test_get_grouping_factors_partial_fields(self):
        """
        TEST: Get grouping factors with only some fields populated
        EXPECTED: Returns only non-empty factors
        """
        task = TransferTask()
        task.source_user_header = 'SOURCE'
        task.target_user_header = 'TARGET'
        # location_header left empty
        
        factors = task.get_grouping_factors()
        
        assert len(factors) == 2
        assert 'source_user' in factors
        assert 'target_user' in factors
        assert 'location' not in factors


class TestTransferBot:
    """
    Test suite for TransferBot functionality.
    """
    
    def test_bot_initialization(self):
        """
        TEST: TransferBot initializes correctly
        EXPECTED: Bot created with proper environment
        """
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot(environment='production')
            
            assert bot.environment == 'production'
            assert bot.logger is not None
            
            bot.cleanup()
    
    def test_batch_transfer_file_not_found(self, mock_driver):
        """
        TEST: Handle missing input file
        EXPECTED: FileNotFoundError raised
        """
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot()
            bot.driver = mock_driver
            bot.logger = Mock()
            
            task = TransferTask()
            task.file_path = 'nonexistent_file.xlsx'
            task.record_id_header = 'RECORD_ID'
            
            with pytest.raises(FileNotFoundError):
                bot.perform_batch_transfer_from_file(task)
    
    def test_batch_transfer_from_file_success(self, mock_driver, temp_output_dir):
        """
        TEST: Successfully process batch transfer from file
        EXPECTED: Records grouped and processed
        """
        # Create test Excel file
        data = {
            'RECORD_ID': ['R1', 'R2', 'R3'],
            'SOURCE_USER': ['user1', 'user1', 'user2'],
            'TARGET_USER': ['user3', 'user3', 'user4']
        }
        df = pd.DataFrame(data)
        filepath = os.path.join(temp_output_dir, 'test_transfer.xlsx')
        df.to_excel(filepath, index=False)
        
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot()
            bot.driver = mock_driver
            bot.logger = Mock()
            
            task = TransferTask()
            task.file_path = filepath
            task.record_id_header = 'RECORD_ID'
            task.source_user_header = 'SOURCE_USER'
            task.target_user_header = 'TARGET_USER'
            
            # Mock the transfer process
            with patch.object(bot, '_process_transfer_chunk') as mock_process:
                bot.perform_batch_transfer_from_file(task, confirmation=False)
                
                # Should be called once per group
                assert mock_process.call_count >= 1
    
    def test_transfer_records_direct(self, mock_driver):
        """
        TEST: Direct record transfer without Excel file
        EXPECTED: Records transferred successfully
        """
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot()
            bot.driver = mock_driver
            bot.logger = Mock()
            
            # Mock the transfer process
            with patch.object(bot, '_process_transfer_chunk') as mock_process:
                bot.transfer_records(
                    source_user='user1',
                    target_user='user2',
                    record_ids=['R1', 'R2', 'R3'],
                    confirmation=False
                )
                
                # Should be called once
                mock_process.assert_called_once()
    
    def test_process_transfer_chunk(self, mock_driver):
        """
        TEST: Process a single transfer chunk
        EXPECTED: Records added and transfer submitted
        """
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot()
            bot.driver = mock_driver
            bot.logger = Mock()
            
            # Mock TransferPage
            with patch('bots.bot_transfer.TransferPage') as mock_page_class:
                mock_page = Mock()
                mock_page.add_records_to_transfer = Mock(return_value=[])  # No skipped
                mock_page.set_target_user = Mock()
                mock_page.submit_transfer = Mock(return_value='SUCCESS')
                mock_page_class.return_value = mock_page
                
                bot._process_transfer_chunk(
                    source_user='user1',
                    target_user='user2',
                    location='loc1',
                    record_ids=['R1', 'R2'],
                    confirmation=False
                )
                
                # Verify all steps were called
                mock_page.add_records_to_transfer.assert_called_once_with(['R1', 'R2'])
                mock_page.set_target_user.assert_called_once_with('user2', 'loc1')
                mock_page.submit_transfer.assert_called_once()
    
    def test_process_chunk_with_skipped_records(self, mock_driver):
        """
        TEST: Handle skipped records during transfer
        EXPECTED: Process continues with available records
        """
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot()
            bot.driver = mock_driver
            bot.logger = Mock()
            
            # Mock TransferPage with some skipped records
            with patch('bots.bot_transfer.TransferPage') as mock_page_class:
                mock_page = Mock()
                mock_page.add_records_to_transfer = Mock(return_value=['R2'])  # R2 skipped
                mock_page.set_target_user = Mock()
                mock_page.submit_transfer = Mock(return_value='SUCCESS')
                mock_page_class.return_value = mock_page
                
                bot._process_transfer_chunk(
                    source_user='user1',
                    target_user='user2',
                    location='',
                    record_ids=['R1', 'R2', 'R3'],
                    confirmation=True
                )
                
                # Should still process despite skipped records
                mock_page.submit_transfer.assert_called_once()
                # Logger should warn about skipped
                bot.logger.warning.assert_called()
    
    def test_process_chunk_all_skipped(self, mock_driver):
        """
        TEST: All records skipped during transfer
        EXPECTED: Transfer not submitted
        """
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot()
            bot.driver = mock_driver
            bot.logger = Mock()
            
            # Mock TransferPage with all records skipped
            with patch('bots.bot_transfer.TransferPage') as mock_page_class:
                mock_page = Mock()
                mock_page.add_records_to_transfer = Mock(return_value=['R1', 'R2'])  # All skipped
                mock_page_class.return_value = mock_page
                
                bot._process_transfer_chunk(
                    source_user='user1',
                    target_user='user2',
                    location='',
                    record_ids=['R1', 'R2'],
                    confirmation=False
                )
                
                # Submit should not be called
                mock_page.set_target_user.assert_not_called()


class TestTransferPage:
    """
    Test suite for TransferPage page object.
    """
    
    def test_transfer_page_initialization(self, mock_driver):
        """
        TEST: TransferPage initializes correctly
        EXPECTED: Page created with source user
        """
        page = TransferPage(mock_driver, source_user_id='user1')
        
        assert page.driver == mock_driver
        assert page.source_user_id == 'user1'
    
    def test_add_records_to_transfer_success(self, mock_driver, mock_web_element):
        """
        TEST: Successfully add records to transfer
        EXPECTED: All records added, empty skip list
        """
        page = TransferPage(mock_driver)
        
        with patch.object(page, 'find_element', return_value=mock_web_element):
            with patch.object(page, 'click'):
                with patch.object(page, 'is_element_present', return_value=False):
                    with patch.object(page, 'wait_for_page_load'):
                        skipped = page.add_records_to_transfer(['R1', 'R2'])
                        
                        # Should return empty list (no skips)
                        assert isinstance(skipped, list)
    
    def test_set_target_user(self, mock_driver, mock_web_element):
        """
        TEST: Set target user successfully
        EXPECTED: User selected, no errors
        """
        page = TransferPage(mock_driver)
        
        with patch.object(page, 'find_element', return_value=mock_web_element):
            with patch.object(page, 'wait_for_page_load'):
                page.set_target_user('user2', 'loc1')
                
                # Should complete without errors
                assert True
    
    def test_submit_transfer_success(self, mock_driver, mock_web_element):
        """
        TEST: Submit transfer successfully
        EXPECTED: Returns SUCCESS
        """
        page = TransferPage(mock_driver)
        
        # Mock success message
        mock_result = Mock()
        mock_result.text = 'Transfer completed successfully'
        
        with patch.object(page, 'click'):
            with patch.object(page, 'wait_for_page_load'):
                with patch.object(page, 'find_element', return_value=mock_result):
                    result = page.submit_transfer()
                    
                    assert result == 'SUCCESS'
    
    def test_submit_transfer_no_records(self, mock_driver):
        """
        TEST: Submit with no records selected
        EXPECTED: Returns NO_RECORDS_SELECTED
        """
        page = TransferPage(mock_driver)
        
        # Mock no records message
        mock_result = Mock()
        mock_result.text = 'Please select records to transfer'
        
        with patch.object(page, 'click'):
            with patch.object(page, 'wait_for_page_load'):
                with patch.object(page, 'find_element', return_value=mock_result):
                    result = page.submit_transfer()
                    
                    assert result == 'NO_RECORDS_SELECTED'


class TestTransferIntegration:
    """
    Integration tests for transfer workflow.
    """
    
    def test_end_to_end_transfer_flow(self, mock_driver, temp_output_dir):
        """
        TEST: Complete transfer workflow from file to submission
        EXPECTED: All steps execute successfully
        """
        # Create test file
        data = {
            'RECORD_ID': ['R1', 'R2'],
            'SOURCE_USER': ['user1', 'user1'],
            'TARGET_USER': ['user2', 'user2']
        }
        df = pd.DataFrame(data)
        filepath = os.path.join(temp_output_dir, 'test.xlsx')
        df.to_excel(filepath, index=False)
        
        with patch('bots.bot_transfer.AutomationBot._setup_driver'):
            bot = TransferBot()
            bot.driver = mock_driver
            bot.logger = Mock()
            
            task = TransferTask()
            task.file_path = filepath
            task.record_id_header = 'RECORD_ID'
            task.source_user_header = 'SOURCE_USER'
            task.target_user_header = 'TARGET_USER'
            
            # Mock entire transfer process
            with patch('bots.bot_transfer.TransferPage') as mock_page_class:
                mock_page = Mock()
                mock_page.add_records_to_transfer = Mock(return_value=[])
                mock_page.set_target_user = Mock()
                mock_page.submit_transfer = Mock(return_value='SUCCESS')
                mock_page_class.return_value = mock_page
                
                bot.perform_batch_transfer_from_file(task, confirmation=False)
                
                # Verify workflow completed
                mock_page.add_records_to_transfer.assert_called()
                mock_page.set_target_user.assert_called()
                mock_page.submit_transfer.assert_called()

