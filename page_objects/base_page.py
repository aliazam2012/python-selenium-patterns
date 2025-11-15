"""
Base Page Object
Provides common functionality for all page objects, demonstrating DRY principle
"""

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging


class BasePage:
    """
    Base page class that all page objects inherit from.
    Encapsulates common web automation patterns.
    """
    
    def __init__(self, driver, timeout=10):
        """
        Initialize base page with WebDriver instance.
        
        Args:
            driver: Selenium WebDriver instance
            timeout: Default timeout for explicit waits
        """
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def find_element(self, by_locator, timeout=None):
        """
        Find element with explicit wait.
        
        Args:
            by_locator: Tuple of (By.TYPE, "locator")
            timeout: Optional custom timeout
            
        Returns:
            WebElement if found
            
        Raises:
            TimeoutException if element not found
        """
        timeout = timeout or self.timeout
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(by_locator)
            )
            return element
        except TimeoutException:
            self.logger.error(f"Element not found: {by_locator}")
            raise
    
    def find_elements(self, by_locator, timeout=None):
        """
        Find multiple elements with explicit wait.
        
        Args:
            by_locator: Tuple of (By.TYPE, "locator")
            timeout: Optional custom timeout
            
        Returns:
            List of WebElements
        """
        timeout = timeout or self.timeout
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(by_locator)
            )
            return self.driver.find_elements(*by_locator)
        except TimeoutException:
            self.logger.warning(f"Elements not found: {by_locator}")
            return []
    
    def click(self, by_locator, timeout=None):
        """
        Click element with explicit wait for clickability.
        
        Args:
            by_locator: Tuple of (By.TYPE, "locator")
            timeout: Optional custom timeout
        """
        timeout = timeout or self.timeout
        element = WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable(by_locator)
        )
        element.click()
        self.logger.debug(f"Clicked element: {by_locator}")
    
    def input_text(self, by_locator, text, timeout=None):
        """
        Input text into element with explicit wait.
        
        Args:
            by_locator: Tuple of (By.TYPE, "locator")
            text: Text to input
            timeout: Optional custom timeout
        """
        element = self.find_element(by_locator, timeout)
        element.clear()
        element.send_keys(text)
        self.logger.debug(f"Input text into {by_locator}")
    
    def get_text(self, by_locator, timeout=None):
        """
        Get text from element with explicit wait.
        
        Args:
            by_locator: Tuple of (By.TYPE, "locator")
            timeout: Optional custom timeout
            
        Returns:
            Text content of element
        """
        element = self.find_element(by_locator, timeout)
        return element.text
    
    def is_element_present(self, by_locator):
        """
        Check if element is present without waiting.
        
        Args:
            by_locator: Tuple of (By.TYPE, "locator")
            
        Returns:
            bool: True if element exists, False otherwise
        """
        try:
            self.driver.find_element(*by_locator)
            return True
        except NoSuchElementException:
            return False
    
    def wait_for_page_load(self, timeout=30):
        """
        Wait for page to fully load.
        
        Args:
            timeout: Maximum wait time
            
        Returns:
            bool: True if loaded, False if timeout
        """
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda driver: driver.execute_script('return document.readyState') == 'complete'
            )
            return True
        except TimeoutException:
            self.logger.error("Page load timeout")
            return False
    
    def switch_to_new_window(self, window_index=1):
        """
        Switch to a specific browser window/tab.
        
        Args:
            window_index: Index of window to switch to
        """
        windows = self.driver.window_handles
        if len(windows) > window_index:
            self.driver.switch_to.window(windows[window_index])
            self.logger.debug(f"Switched to window {window_index}")
        else:
            self.logger.warning(f"Window {window_index} not found")
    
    def close_current_window_and_return(self, main_window_index=0):
        """
        Close current window and return to main window.
        
        Args:
            main_window_index: Index of main window (default: 0)
        """
        try:
            self.driver.close()
            self.driver.switch_to.window(self.driver.window_handles[main_window_index])
            self.logger.debug("Closed current window and returned to main")
        except Exception as e:
            self.logger.error(f"Error closing window: {str(e)}")
    
    def get_current_url(self):
        """
        Get current page URL.
        
        Returns:
            str: Current URL
        """
        return self.driver.current_url
    
    def navigate_to(self, url):
        """
        Navigate to specified URL.
        
        Args:
            url: Target URL
        """
        self.driver.get(url)
        self.logger.info(f"Navigated to: {url}")

