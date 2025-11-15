"""
Transfer Bot
Batch record transfer automation between users

This bot demonstrates:
- Batch processing from Excel files
- Record grouping and chunking
- Multi-step form automation
- Progress tracking and error handling

Inherits from AutomationBot base class for browser management.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from automation_base import AutomationBot
from page_objects.search_page import SearchPage
from page_objects.transfer_page import TransferPage
import pandas as pd
from config import config, constants


class TransferTask:
    """
    Data class for batch transfer configuration.
    Defines the structure and parameters for a transfer operation.
    """
    
    def __init__(self):
        self.file_path = ''
        self.source_user_header = ''  # Column name for source user ID
        self.record_id_header = ''  # Column name for record IDs
        self.target_user_header = ''  # Column name for target user ID
        self.location_header = ''  # Column name for location ID (optional)
    
    def __str__(self):
        """String representation for logging"""
        attrs = vars(self)
        task_specs = '\n'.join(f"  {key}: '{value}'" for key, value in attrs.items())
        return f"{self.__class__.__name__}:\n{task_specs}"
    
    def get_grouping_factors(self):
        """
        Get factors for grouping transfer tasks.
        Groups records by source user, target user, and location.
        
        Returns:
            dict: Column names to group by (excluding empty ones)
        """
        factors = {
            'source_user': self.source_user_header if self.source_user_header else '',
            'target_user': self.target_user_header if self.target_user_header else '',
            'location': self.location_header if self.location_header else ''
        }
        # Remove empty factors
        valid_factors = {k: v for k, v in factors.items() if v}
        return valid_factors


class TransferBot(AutomationBot):
    """
    Bot for automated record transfer between users.
    
    Features:
    - Batch transfer from Excel files
    - Intelligent grouping by source/target/location
    - Chunked processing for large datasets
    - Progress tracking and error recovery
    """
    
    def __init__(self, environment='production', headless=False):
        super().__init__(environment, headless)
        self.logger.info(f"TransferBot initialized for {environment}")
    
    def perform_batch_transfer_from_file(self, task: TransferTask, confirmation=False):
        """
        Execute batch transfer from Excel file.
        
        Workflow:
        1. Load and parse Excel file
        2. Group records by source/target/location
        3. Process each group in chunks
        4. Track progress and handle errors
        
        Args:
            task: TransferTask configuration object
            confirmation: Enable verbose logging and prompts
        """
        if confirmation:
            self.logger.info(f"Starting batch transfer task:\n{task}")
        
        try:
            # Load Excel file
            df = pd.read_excel(task.file_path, dtype=str, keep_default_na=False)
            total_records = df.shape[0]
            
            if confirmation:
                self.logger.info(f"Loaded {total_records} records from file")
            
            # Group records by source/target/location
            grouping_factors = task.get_grouping_factors()
            
            if not grouping_factors:
                self.logger.error("No grouping factors defined. Cannot proceed.")
                return
            
            # Create sub-dataframes for each unique combination
            grouped = df.groupby(list(grouping_factors.values()), as_index=False)
            sub_dfs = {group_key: sub_df for group_key, sub_df in grouped}
            
            if confirmation:
                self.logger.info(
                    f"Records grouped by: {list(grouping_factors.keys())}\n"
                    f"Total groups: {len(sub_dfs)}"
                )
                for idx, combination in enumerate(sub_dfs.keys(), 1):
                    self.logger.info(f"  Group {idx}: {combination}")
            
            # Process each group
            total_groups = len(sub_dfs)
            for group_idx, (group_key, sub_df) in enumerate(sub_dfs.items(), 1):
                
                # Extract group parameters
                group_dict = dict(zip(grouping_factors.keys(), group_key))
                
                source_user = group_dict.get('source_user', '')
                target_user = group_dict.get('target_user', '')
                location = group_dict.get('location', '')
                
                if confirmation:
                    self.logger.info(
                        f"\n{'='*60}\n"
                        f"Processing Group {group_idx}/{total_groups}\n"
                        f"  Source User: {source_user}\n"
                        f"  Target User: {target_user}\n"
                        f"  Location: {location}\n"
                        f"  Records: {len(sub_df)}\n"
                        f"{'='*60}"
                    )
                
                # Extract record IDs for this group
                record_ids = [
                    row[task.record_id_header] 
                    for _, row in sub_df.iterrows()
                ]
                
                # Process in chunks
                chunk_size = constants.get('batch_processing_chunk_size', 50)
                chunks = [
                    record_ids[i:i + chunk_size] 
                    for i in range(0, len(record_ids), chunk_size)
                ]
                
                if confirmation:
                    self.logger.info(f"Split into {len(chunks)} chunks of max {chunk_size} records")
                
                # Process each chunk
                for chunk_idx, chunk in enumerate(chunks, 1):
                    if confirmation:
                        self.logger.info(
                            f"Processing chunk {chunk_idx}/{len(chunks)} "
                            f"({len(chunk)} records)"
                        )
                    
                    try:
                        self._process_transfer_chunk(
                            source_user=source_user,
                            target_user=target_user,
                            location=location,
                            record_ids=chunk,
                            confirmation=confirmation
                        )
                        
                        if confirmation:
                            self.logger.info(f"Chunk {chunk_idx} completed successfully")
                    
                    except Exception as e:
                        self.logger.error(f"Error processing chunk {chunk_idx}: {str(e)}")
                        
                        # Ask user whether to continue
                        if confirmation:
                            response = input(
                                f"\nError occurred. Continue to next chunk? (Y/N): "
                            ).strip().upper()
                            
                            if response != 'Y':
                                self.logger.info("User aborted transfer operation")
                                return
            
            if confirmation:
                self.logger.info(
                    f"\n{'='*60}\n"
                    f"Batch transfer completed successfully!\n"
                    f"Total groups processed: {total_groups}\n"
                    f"Total records: {total_records}\n"
                    f"{'='*60}"
                )
        
        except FileNotFoundError:
            self.logger.error(f"Input file not found: {task.file_path}")
            raise
        
        except Exception as e:
            self.logger.error(f"Batch transfer failed: {str(e)}")
            raise
        
        finally:
            self.cleanup()
    
    def _process_transfer_chunk(self, source_user, target_user, location, 
                                record_ids, confirmation=False):
        """
        Process a single chunk of records for transfer.
        
        Args:
            source_user: Source user identifier
            target_user: Target user identifier
            location: Location identifier (optional)
            record_ids: List of record IDs to transfer
            confirmation: Enable verbose logging
        """
        try:
            # Initialize transfer page
            transfer_page = TransferPage(self.driver, source_user)
            
            if confirmation:
                self.logger.info(f"Adding {len(record_ids)} records to transfer")
            
            # Add records to transfer
            skipped_records = transfer_page.add_records_to_transfer(record_ids)
            
            if skipped_records:
                if confirmation:
                    self.logger.warning(
                        f"Skipped {len(skipped_records)} records: "
                        f"{', '.join(skipped_records)}"
                    )
            
            successfully_added = len(record_ids) - len(skipped_records)
            
            if successfully_added == 0:
                self.logger.warning("No records were added. Skipping this chunk.")
                return
            
            if confirmation:
                self.logger.info(
                    f"Successfully added {successfully_added} records"
                )
            
            # Set target user and location
            if confirmation:
                self.logger.info(f"Setting target user: {target_user}")
            
            transfer_page.set_target_user(target_user, location)
            
            # Submit transfer
            if confirmation:
                self.logger.info("Submitting transfer...")
            
            result = transfer_page.submit_transfer()
            
            if confirmation:
                self.logger.info(f"Transfer result: {result}")
        
        except Exception as e:
            self.logger.error(f"Error during chunk transfer: {str(e)}")
            raise
    
    def transfer_records(self, source_user, target_user, record_ids, 
                        location='', confirmation=False):
        """
        Transfer specific records between users.
        Simpler method for direct transfer without Excel file.
        
        Args:
            source_user: Source user identifier
            target_user: Target user identifier
            record_ids: List of record IDs to transfer
            location: Location identifier (optional)
            confirmation: Enable verbose logging
        """
        try:
            if confirmation:
                self.logger.info(
                    f"Transferring {len(record_ids)} records\n"
                    f"  From: {source_user}\n"
                    f"  To: {target_user}\n"
                    f"  Location: {location or 'default'}"
                )
            
            self._process_transfer_chunk(
                source_user=source_user,
                target_user=target_user,
                location=location,
                record_ids=record_ids,
                confirmation=confirmation
            )
            
            if confirmation:
                self.logger.info("Transfer completed successfully")
        
        except Exception as e:
            self.logger.error(f"Transfer failed: {str(e)}")
            raise
        
        finally:
            self.cleanup()

