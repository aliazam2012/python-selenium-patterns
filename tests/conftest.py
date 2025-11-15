"""
Pytest Configuration and Shared Fixtures
Provides reusable test fixtures and configuration
"""

import pytest
import os
import sys
import tempfile
import shutil
from unittest.mock import Mock, MagicMock
import pandas as pd

# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


@pytest.fixture
def mock_driver():
    """
    Mock WebDriver for testing without actual browser.
    Demonstrates fixture pattern for test isolation.
    """
    driver = MagicMock()
    driver.current_url = "https://www.google.com/search"
    driver.page_source = "<html><body>Test Page</body></html>"
    driver.window_handles = ["main_window", "new_window"]
    
    # Mock execute_script for page ready state
    driver.execute_script = Mock(return_value='complete')
    
    return driver


@pytest.fixture
def mock_config():
    """
    Mock configuration for testing.
    """
    return {
        'file': 'test_input.xlsx',
        'output': '/tmp/test_output',
        'task_mode': 'download',
        'language': 'default',
        'environment': 'production'
    }


@pytest.fixture
def temp_output_dir():
    """
    Create temporary output directory for tests.
    Automatically cleaned up after test completes.
    """
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def sample_excel_file(temp_output_dir):
    """
    Create sample Excel file for testing.
    Returns path to temporary test file.
    """
    data = {
        'RECORD_ID': [1001, 1002, 1003],
        'ORDER': [5001, 5002, 5003],
        'TREATMENT': [7001, 7002, 7003]
    }
    df = pd.DataFrame(data)
    
    filepath = os.path.join(temp_output_dir, 'test_input.xlsx')
    df.to_excel(filepath, index=False)
    
    return filepath


@pytest.fixture
def sample_excel_file_minimal(temp_output_dir):
    """
    Create minimal Excel file with only RECORD_ID column.
    Tests flexible input parsing.
    """
    data = {
        'RECORD_ID': [2001, 2002, 2003]
    }
    df = pd.DataFrame(data)
    
    filepath = os.path.join(temp_output_dir, 'test_minimal.xlsx')
    df.to_excel(filepath, index=False)
    
    return filepath


@pytest.fixture
def sample_excel_file_invalid(temp_output_dir):
    """
    Create Excel file with invalid data.
    Tests error handling for malformed input.
    """
    data = {
        'RECORD_ID': [3001, None, 3003],  # Contains None value
        'ORDER': [6001, 6002, None]
    }
    df = pd.DataFrame(data)
    
    filepath = os.path.join(temp_output_dir, 'test_invalid.xlsx')
    df.to_excel(filepath, index=False)
    
    return filepath


@pytest.fixture
def sample_pdf_files(temp_output_dir):
    """
    Create sample PDF files for testing file operations.
    Returns directory with test PDFs.
    """
    # Create normal size file
    normal_file = os.path.join(temp_output_dir, 'normal_file.pdf')
    with open(normal_file, 'wb') as f:
        f.write(b'PDF content' * 2000)  # ~22KB
    
    # Create small file (< 10KB)
    small_file = os.path.join(temp_output_dir, 'small_file.pdf')
    with open(small_file, 'wb') as f:
        f.write(b'Small')  # < 10KB
    
    return temp_output_dir


@pytest.fixture
def mock_logger():
    """
    Mock logger for testing logging without actual log files.
    """
    logger = MagicMock()
    logger.info = Mock()
    logger.warning = Mock()
    logger.error = Mock()
    logger.debug = Mock()
    
    return logger


@pytest.fixture
def mock_web_element():
    """
    Mock Selenium WebElement for testing page interactions.
    """
    element = MagicMock()
    element.text = "Sample Text"
    element.is_displayed = Mock(return_value=True)
    element.is_enabled = Mock(return_value=True)
    element.click = Mock()
    element.send_keys = Mock()
    element.clear = Mock()
    
    return element

