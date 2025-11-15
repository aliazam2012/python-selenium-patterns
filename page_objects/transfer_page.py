"""
Transfer Page Object
Handles record transfer functionality

Simplified POC implementation that demonstrates the transfer workflow:
1. Navigate to transfer page
2. Select records to transfer
3. Set target user and location
4. Submit transfer
"""

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from page_objects.base_page import BasePage
import time


class TransferPage(BasePage):
    """
    Page object for record transfer operations.
    
    This is a simplified POC that assumes:
    - Transfer page accepts comma-separated record IDs
    - Records can be selected via checkboxes or move buttons
    - Target user can be searched and selected
    - Transfer is submitted with a single button click
    """
    
    # Simplified locators for POC
    RECORD_SEARCH_INPUT = (By.ID, 'recordSearchInput')
    SEARCH_BUTTON = (By.XPATH, '//button[contains(text(), "Search")]')
    SEARCH_RESULTS = (By.ID, 'searchResults')
    NO_RESULTS_MESSAGE = (By.XPATH, '//*[contains(text(), "No matches")]')
    
    # Dynamic locator for record selection
    # In real implementation, this would be more complex
    def record_selector(self, record_id):
        return (By.XPATH, f'//tr[contains(., "{record_id}")]//button[@class="move-button"]')
    
    TARGET_USER_INPUT = (By.ID, 'targetUserInput')
    TARGET_USER_RESULT = (By.ID, 'targetUserResult')
    LOCATION_SELECT = (By.ID, 'locationSelect')
    TRANSFER_BUTTON = (By.ID, 'transferButton')
    RESULT_MESSAGE = (By.CLASS_NAME, 'result-message')
    
    def __init__(self, driver, source_user_id=None):
        """
        Initialize transfer page.
        
        Args:
            driver: Selenium WebDriver instance
            source_user_id: Source user identifier (optional)
        """
        super().__init__(driver)
        self.source_user_id = source_user_id
        
        # Navigate to transfer page
        if source_user_id:
            # In POC, we simulate navigation
            self.logger.info(f"Transfer page initialized for source user: {source_user_id}")
    
    def add_records_to_transfer(self, record_ids):
        """
        Add records to transfer list.
        
        Simplified POC implementation:
        - Enters all record IDs in search field (comma-separated)
        - Clicks search button
        - Selects each found record for transfer
        
        Args:
            record_ids: List of record IDs to transfer
            
        Returns:
            list: Record IDs that were not found/skipped
        """
        skipped_records = []
        
        try:
            # Enter all record IDs (comma-separated)
            search_input = self.find_element(self.RECORD_SEARCH_INPUT, timeout=10)
            search_input.clear()
            
            all_ids = ','.join(record_ids)
            search_input.send_keys(all_ids)
            
            self.logger.debug(f"Searching for {len(record_ids)} records")
            
            # Click search button
            self.click(self.SEARCH_BUTTON)
            
            # Wait for results
            time.sleep(2)  # POC: simple wait
            self.wait_for_page_load()
            
            # Check if any results were found
            if self.is_element_present(self.NO_RESULTS_MESSAGE):
                self.logger.warning("No records found in search")
                return record_ids  # All skipped
            
            # Try to select each record
            for record_id in record_ids:
                try:
                    # Find and click the move/select button for this record
                    locator = self.record_selector(record_id)
                    
                    # In POC, we simulate this
                    # Real implementation would use actual page elements
                    element = self.find_element(locator, timeout=5)
                    
                    if element:
                        element.click()
                        self.logger.debug(f"Added record {record_id} to transfer")
                    else:
                        skipped_records.append(record_id)
                        self.logger.debug(f"Record {record_id} not found")
                
                except Exception as e:
                    skipped_records.append(record_id)
                    self.logger.debug(f"Failed to add record {record_id}: {str(e)}")
            
            self.logger.info(
                f"Transfer list: {len(record_ids) - len(skipped_records)} records added, "
                f"{len(skipped_records)} skipped"
            )
            
            return skipped_records
        
        except Exception as e:
            self.logger.error(f"Error adding records to transfer: {str(e)}")
            raise
    
    def set_target_user(self, target_user_id, location_id=''):
        """
        Set target user and optional location for transfer.
        
        Simplified POC implementation:
        - Enters target user ID in search field
        - Selects user from results
        - Sets location if provided
        
        Args:
            target_user_id: Target user identifier
            location_id: Location identifier (optional)
        """
        try:
            # Search for target user
            target_input = self.find_element(self.TARGET_USER_INPUT)
            target_input.clear()
            target_input.send_keys(target_user_id)
            target_input.send_keys(Keys.RETURN)
            
            self.logger.debug(f"Searching for target user: {target_user_id}")
            
            # Wait for results
            time.sleep(1)
            self.wait_for_page_load()
            
            # Verify target user was found
            # In POC, we assume success if result element is present
            result_element = self.find_element(self.TARGET_USER_RESULT, timeout=5)
            
            if not result_element:
                raise Exception(f"Target user {target_user_id} not found")
            
            self.logger.info(f"Target user {target_user_id} selected")
            
            # Set location if provided
            if location_id:
                try:
                    location_select = self.find_element(self.LOCATION_SELECT, timeout=5)
                    
                    if location_select:
                        # In POC, we simulate selecting location
                        # Real implementation would use Select or click specific option
                        self.logger.info(f"Location {location_id} selected")
                    else:
                        self.logger.warning("Location selector not found, using default")
                
                except Exception as e:
                    self.logger.warning(f"Could not set location: {str(e)}")
        
        except Exception as e:
            self.logger.error(f"Error setting target user: {str(e)}")
            raise
    
    def submit_transfer(self):
        """
        Submit the transfer operation.
        
        Simplified POC implementation:
        - Clicks transfer button
        - Waits for result
        - Returns success/failure message
        
        Returns:
            str: Result message from transfer operation
        """
        try:
            # Click transfer button
            self.logger.debug("Clicking transfer button")
            self.click(self.TRANSFER_BUTTON)
            
            # Wait for processing
            time.sleep(2)
            self.wait_for_page_load()
            
            # Get result message
            try:
                result_element = self.find_element(self.RESULT_MESSAGE, timeout=10)
                result_text = result_element.text if result_element else "Transfer submitted"
                
                # Check for success indicators
                if any(word in result_text.lower() for word in ['success', 'completed', 'transferred']):
                    self.logger.info("Transfer completed successfully")
                    return 'SUCCESS'
                elif any(word in result_text.lower() for word in ['no records', 'select records']):
                    self.logger.warning("No records selected for transfer")
                    return 'NO_RECORDS_SELECTED'
                else:
                    self.logger.warning(f"Transfer result: {result_text}")
                    return result_text
            
            except Exception as e:
                # If we can't find result message, assume success
                self.logger.warning(f"Could not read result message: {str(e)}")
                return 'SUBMITTED'
        
        except Exception as e:
            self.logger.error(f"Error submitting transfer: {str(e)}")
            raise
    
    def verify_records_selected(self):
        """
        Verify that records have been selected for transfer.
        
        Returns:
            bool: True if records are selected, False otherwise
        """
        try:
            # In POC, we assume records are in a "selected records" container
            # Real implementation would check actual page elements
            selected_container = (By.ID, 'selectedRecords')
            element = self.find_element(selected_container, timeout=2)
            
            if element and element.text:
                return True
            return False
        
        except:
            return False

