"""
Search Page Object
Demonstrates interaction with search functionality
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from page_objects.base_page import BasePage
import time


class SearchPage(BasePage):
    """
    Page object for search functionality.
    Demonstrates element location and interaction patterns.
    """
    
    # Locators
    SEARCH_INPUT = (By.NAME, "q")
    SEARCH_BUTTON = (By.NAME, "btnK")
    SEARCH_RESULTS = (By.ID, "search")
    
    def __init__(self, driver):
        super().__init__(driver)
    
    def search_record(self, record_id):
        """
        Search for a record by ID.
        
        Args:
            record_id: ID to search for
            
        Returns:
            dict: Record information including id and name
        """
        self.logger.info(f"Searching for record: {record_id}")
        
        try:
            # Input search term
            search_box = self.find_element(self.SEARCH_INPUT, timeout=10)
            search_box.clear()
            search_box.send_keys(str(record_id))
            search_box.send_keys(Keys.RETURN)
            
            # Wait for results to load
            time.sleep(2)
            self.wait_for_page_load()
            
            # Extract record information
            # In real scenario, this would parse actual page data
            record_info = {
                'id': str(record_id),
                'name': f'Record_{record_id}',
                'status': 'found'
            }
            
            self.logger.info(f"Found record: {record_info}")
            return record_info
            
        except Exception as e:
            self.logger.error(f"Error searching for record {record_id}: {str(e)}")
            return {
                'id': str(record_id),
                'name': '',
                'status': 'error'
            }
    
    def navigate_to_search_page(self, base_url):
        """
        Navigate to search page.
        
        Args:
            base_url: Base URL of the application
        """
        self.navigate_to(base_url)
        self.wait_for_page_load()

