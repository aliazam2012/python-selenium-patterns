"""
Base Automation Bot
Provides core automation infrastructure and browser management
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import logging
import sys
import os
import platform


class AutomationBot:
    """
    Base class for all automation bots.
    Handles WebDriver lifecycle, logging, and common utilities.
    """
    
    def __init__(self, environment='production', headless=False):
        """
        Initialize automation bot with browser and logging.
        
        Args:
            environment: Target environment (production, staging, qa, dev)
            headless: Run browser in headless mode
        """
        self.environment = environment
        self.headless = headless
        self.driver = None
        self.logger = self._setup_logging()
        self._setup_driver()
    
    def _setup_logging(self):
        """
        Configure logging with both console and file output.
        Demonstrates proper logging configuration for enterprise automation.
        
        Returns:
            logging.Logger: Configured logger instance
        """
        logger = logging.getLogger(self.__class__.__name__)
        logger.setLevel(logging.DEBUG)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        
        # File handler
        file_handler = logging.FileHandler('automation.log')
        file_handler.setLevel(logging.DEBUG)
        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        
        # Add handlers
        if not logger.handlers:
            logger.addHandler(console_handler)
            logger.addHandler(file_handler)
        
        return logger
    
    def _setup_driver(self):
        """
        Initialize Selenium WebDriver with optimized settings.
        Demonstrates browser automation best practices.
        """
        try:
            chrome_options = Options()
            
            # Headless mode
            if self.headless:
                chrome_options.add_argument('--headless')
            
            # Performance optimizations
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            
            # Download settings (for PDF handling)
            prefs = {
                'download.default_directory': os.path.abspath('output'),
                'download.prompt_for_download': False,
                'download.directory_upgrade': True,
                'plugins.always_open_pdf_externally': True,  # Download PDFs instead of opening
                'profile.default_content_settings.popups': 0
            }
            chrome_options.add_experimental_option('prefs', prefs)
            
            # Detect ChromeDriver path based on OS
            system = platform.system()
            if system == 'Darwin':  # macOS
                driver_path = 'drivers/chromedriver'
            elif system == 'Windows':
                driver_path = 'drivers/chromedriver.exe'
            else:  # Linux
                driver_path = 'drivers/chromedriver'
            
            # Initialize driver
            if os.path.exists(driver_path):
                service = Service(driver_path)
                self.driver = webdriver.Chrome(service=service, options=chrome_options)
            else:
                # Try system PATH
                self.driver = webdriver.Chrome(options=chrome_options)
            
            # Set implicit wait
            self.driver.implicitly_wait(5)
            
            # Maximize window
            self.driver.maximize_window()
            
            self.logger.info(f"WebDriver initialized successfully for {self.environment}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize WebDriver: {str(e)}")
            raise
    
    def close_tab_and_return_to_main(self):
        """
        Helper method to close current tab and return to main window.
        Demonstrates proper cleanup in multi-tab automation.
        """
        try:
            self.driver.close()
            self.driver.switch_to.window(self.driver.window_handles[0])
            self.logger.debug("Closed tab and returned to main window")
        except Exception as e:
            self.logger.error(f"Error closing tab: {str(e)}")
    
    def is_url_valid(self, url, expected_domains):
        """
        Validate if URL matches expected domains.
        
        Args:
            url: URL to validate
            expected_domains: List of expected domain patterns
            
        Returns:
            bool: True if URL is valid, False otherwise
        """
        url_lower = url.lower()
        for domain in expected_domains:
            if domain.lower() in url_lower:
                return True
        return False
    
    def cleanup(self):
        """
        Clean up resources and close browser.
        Essential for proper resource management in automation.
        """
        try:
            if self.driver:
                self.driver.quit()
                self.logger.info("Browser closed successfully")
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit with automatic cleanup."""
        self.cleanup()

