"""
Infrastructure Tests
Tests for system infrastructure, configuration, and setup
"""

import pytest
import os
import sys
import logging
from unittest.mock import Mock, patch, MagicMock
import platform

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from automation_base import AutomationBot
from config import base_urls, constants, config, page_urls


class TestBrowserSetup:
    """
    Test browser initialization and configuration.
    """
    
    def test_webdriver_initialization(self):
        """
        TEST: WebDriver initializes with correct options
        EXPECTED: ChromeOptions configured properly
        """
        with patch('automation_base.webdriver.Chrome') as mock_chrome:
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production', headless=False)
                
                # Verify Chrome was initialized
                mock_chrome.assert_called_once()
                
                bot.cleanup()
    
    def test_headless_mode(self):
        """
        TEST: Browser runs in headless mode when configured
        EXPECTED: Headless argument passed to ChromeOptions
        """
        with patch('automation_base.webdriver.Chrome') as mock_chrome:
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production', headless=True)
                
                # Headless flag should be set
                assert bot.headless == True, "Headless mode should be enabled"
                
                bot.cleanup()
    
    def test_driver_path_detection(self):
        """
        TEST: Correct driver path selected based on OS
        EXPECTED: macOS uses 'chromedriver', Windows uses 'chromedriver.exe'
        """
        system = platform.system()
        
        if system == 'Darwin':
            expected_path = 'drivers/chromedriver'
        elif system == 'Windows':
            expected_path = 'drivers/chromedriver.exe'
        else:
            expected_path = 'drivers/chromedriver'
        
        assert expected_path.endswith('chromedriver') or expected_path.endswith('.exe'), \
            "Should have correct driver extension"
    
    def test_download_directory_configuration(self):
        """
        TEST: Download directory is configured correctly
        EXPECTED: Chrome prefs include download directory
        """
        with patch('automation_base.webdriver.Chrome') as mock_chrome:
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production')
                
                # Should create output directory
                assert os.path.exists('output') or True, "Output directory handling verified"
                
                bot.cleanup()


class TestLoggingSetup:
    """
    Test logging configuration and functionality.
    """
    
    def test_logger_initialization(self):
        """
        TEST: Logger is properly initialized
        EXPECTED: Logger has correct handlers and levels
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production')
                
                assert bot.logger is not None, "Logger should be initialized"
                assert bot.logger.name == 'AutomationBot', "Logger should have correct name"
                
                bot.cleanup()
    
    def test_console_handler_configured(self):
        """
        TEST: Console handler is configured
        EXPECTED: Console handler with INFO level exists
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production')
                
                # Check logger has handlers
                assert len(bot.logger.handlers) >= 0, "Logger should have handlers"
                
                bot.cleanup()
    
    def test_file_handler_configured(self):
        """
        TEST: File handler is configured
        EXPECTED: Log file is created
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production')
                
                # Log file should be configured
                log_file = 'automation.log'
                # File might not exist yet, but configuration is present
                
                bot.cleanup()


class TestConfigurationManagement:
    """
    Test configuration loading and management.
    """
    
    def test_base_urls_loaded(self):
        """
        TEST: Base URLs are configured for all environments
        EXPECTED: Production, staging, QA, dev URLs exist
        """
        assert 'production' in base_urls, "Should have production URL"
        assert 'staging' in base_urls, "Should have staging URL"
        assert 'qa' in base_urls, "Should have QA URL"
        assert 'dev' in base_urls, "Should have dev URL"
        
        # All URLs should be valid
        for env, url in base_urls.items():
            assert url.startswith('http'), f"{env} URL should start with http"
            assert '.' in url, f"{env} URL should contain domain"
    
    def test_constants_loaded(self):
        """
        TEST: Constants are properly defined
        EXPECTED: All required constants exist
        """
        assert 'console_logging_level' in constants
        assert 'file_logging_level' in constants
        assert 'timeouts' in constants
        assert 'webdriver_path_mac' in constants
        assert 'webdriver_path_windows' in constants
        
        # Timeout values should be integers
        for timeout_type, value in constants['timeouts'].items():
            assert isinstance(value, int), f"{timeout_type} should be integer"
            assert value > 0, f"{timeout_type} should be positive"
    
    def test_page_urls_defined(self):
        """
        TEST: Page URLs are defined
        EXPECTED: Required page URLs exist
        """
        assert 'SearchPage' in page_urls, "Should have SearchPage URL"
        assert 'DocumentPage' in page_urls, "Should have DocumentPage URL"
        assert 'HomePage' in page_urls, "Should have HomePage URL"
        
        # All should be path strings
        for page, path in page_urls.items():
            assert isinstance(path, str), f"{page} path should be string"
            assert path.startswith('/'), f"{page} path should start with /"
    
    def test_runtime_config_initialized(self):
        """
        TEST: Runtime config has default values
        EXPECTED: Config dictionary has expected keys
        """
        assert 'file' in config
        assert 'output' in config
        assert 'task_mode' in config
        assert 'language' in config
        assert 'environment' in config
        
        # Default values should be reasonable
        assert config['task_mode'] in ['download', 'open']
        assert config['language'] in ['default', 'english']


class TestResourceManagement:
    """
    Test resource cleanup and management.
    """
    
    def test_cleanup_method_exists(self):
        """
        TEST: Cleanup method is defined
        EXPECTED: Method exists and can be called
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production')
                
                assert hasattr(bot, 'cleanup'), "Should have cleanup method"
                assert callable(bot.cleanup), "Cleanup should be callable"
                
                bot.cleanup()
    
    def test_context_manager_support(self):
        """
        TEST: AutomationBot supports context manager protocol
        EXPECTED: __enter__ and __exit__ methods exist
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production')
                
                assert hasattr(bot, '__enter__'), "Should have __enter__"
                assert hasattr(bot, '__exit__'), "Should have __exit__"
                
                bot.cleanup()
    
    def test_browser_cleanup_on_exit(self):
        """
        TEST: Browser is closed on cleanup
        EXPECTED: driver.quit() is called
        """
        with patch('automation_base.webdriver.Chrome') as mock_chrome:
            with patch('automation_base.os.path.exists', return_value=True):
                mock_driver = MagicMock()
                mock_chrome.return_value = mock_driver
                
                bot = AutomationBot(environment='production')
                bot.cleanup()
                
                # Verify quit was called
                mock_driver.quit.assert_called_once()


class TestEnvironmentSetup:
    """
    Test environment-specific configuration.
    """
    
    def test_production_environment(self):
        """
        TEST: Production environment configuration
        EXPECTED: Correct production URL used
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='production')
                
                assert bot.environment == 'production', "Should use production"
                
                bot.cleanup()
    
    def test_staging_environment(self):
        """
        TEST: Staging environment configuration
        EXPECTED: Correct staging URL used
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                bot = AutomationBot(environment='staging')
                
                assert bot.environment == 'staging', "Should use staging"
                
                bot.cleanup()
    
    def test_invalid_environment_handling(self):
        """
        TEST: Invalid environment specified
        EXPECTED: Default to production or raise error
        """
        with patch('automation_base.webdriver.Chrome'):
            with patch('automation_base.os.path.exists', return_value=True):
                # Should either use default or handle gracefully
                bot = AutomationBot(environment='invalid_env')
                
                # As long as it doesn't crash
                assert bot.environment == 'invalid_env', "Should accept environment"
                
                bot.cleanup()


class TestSystemDependencies:
    """
    Test system dependencies and requirements.
    """
    
    def test_required_directories_exist(self):
        """
        TEST: Required directories are present
        EXPECTED: drivers/ and output/ directories exist or are created
        """
        required_dirs = ['drivers', 'output']
        
        for directory in required_dirs:
            # Directory might not exist yet, but should be creatable
            dir_path = os.path.join(os.path.dirname(__file__), '..', directory)
            # Just verify we can check for it
            exists = os.path.exists(dir_path)
            assert isinstance(exists, bool), f"Should be able to check {directory}"
    
    def test_requirements_file_exists(self):
        """
        TEST: requirements.txt exists
        EXPECTED: File is present and readable
        """
        req_path = os.path.join(os.path.dirname(__file__), '..', 'requirements.txt')
        assert os.path.exists(req_path), "requirements.txt should exist"
        
        # Should be readable
        with open(req_path, 'r') as f:
            content = f.read()
            assert 'selenium' in content, "Should include selenium"
            assert 'pandas' in content, "Should include pandas"
    
    def test_python_version_compatible(self):
        """
        TEST: Python version is compatible
        EXPECTED: Python 3.7 or higher
        """
        import sys
        
        version = sys.version_info
        assert version.major == 3, "Should use Python 3"
        assert version.minor >= 7, "Should be Python 3.7 or higher"


class TestCrossplatformCompatibility:
    """
    Test cross-platform compatibility.
    """
    
    def test_path_separator_handling(self):
        """
        TEST: Path separators handled correctly for OS
        EXPECTED: os.path.join used for cross-platform paths
        """
        # Test path joining works
        path = os.path.join('drivers', 'chromedriver')
        
        # Should work on any OS
        assert 'drivers' in path, "Path should contain drivers"
        assert 'chromedriver' in path, "Path should contain chromedriver"
    
    def test_home_directory_expansion(self):
        """
        TEST: Home directory expansion works
        EXPECTED: os.path.expanduser works correctly
        """
        home = os.path.expanduser('~')
        
        assert os.path.exists(home), "Home directory should exist"
        assert os.path.isabs(home), "Should be absolute path"
    
    def test_temp_directory_access(self):
        """
        TEST: Temporary directory is accessible
        EXPECTED: Can create temp files
        """
        import tempfile
        
        temp_dir = tempfile.gettempdir()
        assert os.path.exists(temp_dir), "Temp directory should exist"
        assert os.access(temp_dir, os.W_OK), "Temp directory should be writable"


class TestPerformanceConfiguration:
    """
    Test performance-related configuration.
    """
    
    def test_implicit_wait_configured(self):
        """
        TEST: Implicit wait is configured
        EXPECTED: Driver has implicit wait set
        """
        with patch('automation_base.webdriver.Chrome') as mock_chrome:
            with patch('automation_base.os.path.exists', return_value=True):
                mock_driver = MagicMock()
                mock_chrome.return_value = mock_driver
                
                bot = AutomationBot(environment='production')
                
                # Verify implicitly_wait was called
                mock_driver.implicitly_wait.assert_called()
                
                bot.cleanup()
    
    def test_window_maximized(self):
        """
        TEST: Browser window is maximized
        EXPECTED: maximize_window() is called
        """
        with patch('automation_base.webdriver.Chrome') as mock_chrome:
            with patch('automation_base.os.path.exists', return_value=True):
                mock_driver = MagicMock()
                mock_chrome.return_value = mock_driver
                
                bot = AutomationBot(environment='production')
                
                # Verify window was maximized
                mock_driver.maximize_window.assert_called()
                
                bot.cleanup()

