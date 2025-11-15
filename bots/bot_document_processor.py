"""
Document Processor Bot
Advanced batch document processing and download automation

This bot demonstrates enterprise-level automation patterns:
- Batch processing with progress tracking
- Sophisticated retry logic and error recovery
- Real-time statistics and reporting
- Multi-phase processing with automatic reprocessing
- URL tracking and export

Inherits from AutomationBot base class for browser management and common utilities.
"""

import sys
import os
# Add parent directory to path for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from page_objects.search_page import SearchPage
from page_objects.document_page import DocumentPage
from automation_base import AutomationBot
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException
import pandas as pd
from config import config, constants, base_urls
import glob
import time
import os
import re
import csv


class DocumentProcessor(AutomationBot):
    """
    Advanced document processor with batch automation capabilities.
    Showcases production-ready automation engineering patterns.
    """

    def process_documents_batch(self, confirmation=False):
        """
        Main entry point for batch document processing.
        Implements two-phase processing: initial run + automatic retry.
        
        Args:
            confirmation: Enable verbose logging and confirmations
        """
        # Parse input file into record map
        input_file = config.get('file')
        record_order_map = self.parse_input_file(input_file, confirmation)

        # Phase 1: Initial processing
        problematic_records = self.process_records(
            record_order_map, 
            confirmation
        )
        
        # Phase 2: Automatic retry of problematic records
        if problematic_records:
            if confirmation:
                self.logger.info(f'\n{"="*60}')
                self.logger.info(f'REPROCESSING {len(problematic_records)} '
                                 f'PROBLEMATIC RECORDS')
                self.logger.info(f'{"="*60}')
            
            # Create retry map with only problematic records
            retry_map = {
                rid: record_order_map[rid] 
                for rid in problematic_records 
                if rid in record_order_map
            }
            
            if retry_map:
                # Retry with extended timeouts
                self.process_records(retry_map, confirmation, is_retry=True)
            else:
                if confirmation:
                    self.logger.warning('No matching records found for retry')
        else:
            if confirmation:
                self.logger.info('No problematic records - all processing successful!')

    def parse_input_file(self, input_file, confirmation=False):
        """
        Parse Excel input file into record mapping.
        Demonstrates robust file parsing with flexible column detection.
        
        Args:
            input_file: Path to Excel file
            confirmation: Enable logging
            
        Returns:
            dict: Mapping of record_id -> [order_id, treatment_id]
        """
        record_data = pd.read_excel(input_file)
        
        if confirmation:
            self.logger.info(f'Total {record_data.shape[0]} records to process')
        
        record_order_map = {}
        
        # Flexible column detection
        has_order_col = 'ORDER' in record_data.columns
        has_treatment_col = 'TREATMENT' in record_data.columns
        
        if confirmation:
            cols_msg = "File contains: RECORD_ID"
            if has_order_col:
                cols_msg += ", ORDER"
            if has_treatment_col:
                cols_msg += ", TREATMENT"
            self.logger.info(cols_msg)
        
        # Parse each row with error handling
        for index, row in record_data.iterrows():
            # Skip rows with missing required data
            if pd.isna(row['RECORD_ID']):
                if confirmation:
                    self.logger.warning(f'Skipping row {index + 1}: Missing RECORD_ID')
                continue
            
            record_id = str(int(row['RECORD_ID']))
            
            # Default values for optional columns
            order_id = '0'
            treatment_id = '0'

            # Extract order ID if present
            if has_order_col and not pd.isna(row['ORDER']):
                order_id = str(int(row['ORDER']))

            # Extract treatment ID if present
            if has_treatment_col and not pd.isna(row['TREATMENT']):
                treatment_id = str(int(row['TREATMENT']))
            
            record_order_map[record_id] = [order_id, treatment_id]
        
        return record_order_map

    def process_records(self, record_order_map, confirmation=False, is_retry=False):
        """
        Process each record to download documents.
        Implements sophisticated progress tracking and error handling.
        
        Args:
            record_order_map: Dict mapping record_id -> [order_id, treatment_id]
            confirmation: Enable verbose logging
            is_retry: Whether this is a retry pass
            
        Returns:
            set: Problematic record IDs requiring attention
        """
        output_dir = config['output']
        
        # Error tracking
        skipped = {}
        generation_failed = {}
        
        # Progress tracking
        total_records = len(record_order_map)
        current_record = 0
        
        # Time tracking for statistics
        start_time = time.time()
        last_checkpoint = start_time
        checkpoint_interval = 1800  # 30 minutes
        
        # Session statistics (reset every 30 minutes)
        session_stats = {
            'downloaded': 0,
            'skipped': 0,
            'failed': 0,
            'start_record': 0
        }
        session_number = 0
        
        # URL tracking for export
        document_urls = {}
        session_urls = {}

        if confirmation:
            task_mode = config.get('task_mode', 'download')
            task_desc = 'opening and verifying' if task_mode == 'open' else 'downloading'
            process_type = 'RETRY' if is_retry else f'Starting document {task_desc}'
            
            self.logger.info(f'{process_type} for {total_records} records')
            self.logger.info(f'Task mode: {task_mode}')
            self.logger.info(f'30-minute progress updates enabled')

        # Main processing loop
        for record_id, order_data in record_order_map.items():
            current_record += 1
            order_id = order_data[0]
            treatment_id = order_data[1]
            
            if confirmation:
                self.logger.info(
                    f'Processing ({current_record}/{total_records}) - '
                    f'Record ID {record_id}'
                )

            # Search for record
            search_page = SearchPage(self.driver)
            record = search_page.search_record(record_id)
            filename = f"{record['name']}_({record['id']})"
            
            # Navigate to document based on configuration
            if not self._navigate_to_document(
                record_id, order_id, treatment_id, 
                skipped, confirmation, is_retry
            ):
                continue

            # Switch to document tab
            self.driver.switch_to.window(self.driver.window_handles[1])
            
            # Wait for page load with timeout handling
            try:
                wait = WebDriverWait(self.driver, 30)
                wait.until(lambda driver: driver.execute_script(
                    'return document.readyState') == 'complete')
            except Exception as e:
                if confirmation:
                    self.logger.warning(
                        f'Page load timeout for record {record_id}: {str(e)}'
                    )
                skipped[record_id] = order_id
                session_stats['skipped'] += 1
                self.close_tab_and_return_to_main()
                continue

            # Validate we're on correct page
            current_url = self.driver.current_url
            if not self._is_document_page(current_url):
                if confirmation:
                    self.logger.warning(
                        f'Not on document page for record {record_id}. '
                        f'URL: {current_url}'
                    )
                skipped[record_id] = order_id
                session_stats['skipped'] += 1
                self.close_tab_and_return_to_main()
                continue

            # Check for generation failure indicators
            if 'retryCount' in current_url or 'error' in current_url.lower():
                if confirmation:
                    self.logger.warning(
                        f'Document generation failed for record {record_id}'
                    )
                generation_failed[record_id] = order_id
                session_stats['failed'] += 1
                self.close_tab_and_return_to_main()
                continue

            # Execute task based on mode
            task_mode = config.get('task_mode', 'download')
            
            if task_mode == 'download':
                # Download document
                if confirmation:
                    self.logger.info(f'Downloading document for {filename}')
                
                try:
                    file_count = self._download_document(
                        filename, record_id, is_retry
                    )
                    
                    # Rename downloaded file
                    if confirmation:
                        self.logger.info(f'Renaming file for {filename}')
                    self._rename_downloaded_file(
                        file_count, output_dir, filename, confirmation
                    )
                        
                except TimeoutError as e:
                    if confirmation:
                        self.logger.warning(
                            f'Timeout for record {record_id}: {str(e)}'
                        )
                    skipped[record_id] = order_id
                    session_stats['skipped'] += 1
                    self.close_tab_and_return_to_main()
                    continue
            else:
                # Just verify document opened
                if confirmation:
                    self.logger.info(
                        f'Document successfully opened and verified for {filename}'
                    )

            # Success - update statistics
            session_stats['downloaded'] += 1
            
            # Capture document URL
            try:
                doc_url = self.driver.current_url
                document_urls[record_id] = doc_url
                session_urls[record_id] = doc_url
                if confirmation:
                    self.logger.info(f'Captured document URL for record {record_id}')
            except Exception as e:
                self.logger.warning(f'Could not capture URL for {record_id}: {str(e)}')
            
            # Cleanup and return to main window
            self.close_tab_and_return_to_main()
            
            # Check for 30-minute checkpoint
            current_time = time.time()
            if current_time - last_checkpoint >= checkpoint_interval:
                self._print_checkpoint_update(
                    current_record, total_records,
                    session_stats, len(skipped), len(generation_failed),
                    start_time, current_time, last_checkpoint, is_retry
                )
                
                # Export session URLs
                session_number += 1
                self._export_urls_to_csv(session_urls, session_number)
                
                # Reset session stats
                last_checkpoint = current_time
                session_stats = {
                    'downloaded': 0,
                    'skipped': 0,
                    'failed': 0,
                    'start_record': current_record
                }
                session_urls = {}

        # Check for small/corrupt files (download mode only)
        task_mode = config.get('task_mode', 'download')
        small_files = []
        if task_mode == 'download':
            small_files = self._check_small_files(output_dir)
        
        # Log processing summary
        if confirmation:
            self._log_processing_summary(
                total_records, current_record,
                skipped, generation_failed, small_files,
                output_dir, task_mode
            )
        
        # Print final comprehensive statistics
        end_time = time.time()
        self._print_final_statistics(
            total_records, current_record,
            len(skipped), len(generation_failed),
            start_time, end_time, is_retry
        )
        
        # Export any remaining URLs
        if session_urls:
            session_number += 1
            self._export_urls_to_csv(session_urls, session_number)
        
        # Get problematic records for retry
        problematic_records = self._get_problematic_records(
            skipped, small_files, generation_failed
        )
        
        # List problematic records (initial run only)
        if not is_retry:
            self._list_problematic_records(problematic_records)
            self._list_generation_failed_records(generation_failed)
        
        return problematic_records

    def _navigate_to_document(self, record_id, order_id, treatment_id,
                             skipped, confirmation, is_retry):
        """
        Navigate to document page.
        Demonstrates multi-step navigation with comprehensive error handling.
        
        Returns:
            bool: True to continue, False to skip record
        """
        language_pref = config.get('language', 'default')
        
        try:
            doc_page = DocumentPage(self.driver, record_id)
            
            # Navigate based on language preference
            if language_pref == 'default':
                response = doc_page.navigate_to_document_view()
                
                if response != 'success':
                    if response == 'SignInError':
                        if confirmation:
                            self.logger.warning(
                                f'Sign-in error for record {record_id}'
                            )
                    else:
                        if confirmation:
                            self.logger.info(
                                f'Failed to access document for record {record_id}: '
                                f'{response}'
                            )
                    skipped[record_id] = order_id
                    self.close_tab_and_return_to_main()
                    return False
            
            elif language_pref == 'english':
                # Find and click document link
                num_links = doc_page.find_document_link(order_id, treatment_id)
                
                if num_links == -1:
                    if confirmation:
                        self.logger.info(
                            f'Order {order_id} not found for record {record_id}'
                        )
                    skipped[record_id] = order_id
                    return False
                elif num_links == 0:
                    if confirmation:
                        self.logger.info(
                            f'No document link found for order {order_id}'
                        )
                    skipped[record_id] = order_id
                    return False
                elif num_links > 1:
                    self.logger.info(
                        f'Multiple links found for record {record_id}'
                    )
            
            return True
            
        except Exception as e:
            self.logger.error(f'Navigation error for record {record_id}: {str(e)}')
            skipped[record_id] = order_id
            return False

    def _download_document(self, filename, record_id, is_retry=False, timeout=30):
        """
        Download document using browser print function.
        Demonstrates PDF generation and download handling.
        
        Args:
            filename: Target filename
            record_id: Record identifier
            is_retry: Whether this is a retry attempt
            timeout: Operation timeout
            
        Returns:
            int: Number of files before download (for tracking)
        """
        start_time = time.time()
        output_dir = config['output']

        # Wait for page ready state
        while self.driver.execute_script('return document.readyState') != 'complete':
            if time.time() - start_time > timeout:
                raise TimeoutError(
                    f'Unable to download {filename} within timeout'
                )

        # Count existing files
        pdf_files = glob.glob(os.path.join(output_dir, '*.pdf'))
        file_count = len(pdf_files)
        
        # Wait for document to fully load
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(
                lambda driver: driver.execute_script(
                    'return document.readyState') == 'complete'
            )
            self.logger.info(f'Document loaded, proceeding with download for {filename}')
        except TimeoutException:
            raise TimeoutError(
                f'Document load failed for {filename} within {timeout}s'
            )
        
        # Extended wait for retries
        sleep_time = 5 if is_retry else 1
        time.sleep(sleep_time)

        # Trigger browser print (simulates download)
        self.driver.execute_script('window.print();')
        
        # Wait for print dialog handling
        try:
            wait = WebDriverWait(self.driver, timeout)
            wait.until(
                lambda driver: driver.execute_script(
                    'return document.readyState') == 'complete'
            )
        except TimeoutException:
            raise TimeoutError(f'Print dialog timeout for {filename}')

        return file_count

    def _rename_downloaded_file(self, file_count, output_dir, filename,
                               confirmation=False, timeout=300):
        """
        Rename most recently downloaded file.
        Demonstrates file system operations with timeout handling.
        
        Args:
            file_count: Number of files before download
            output_dir: Output directory path
            filename: Target filename
            confirmation: Enable logging
            timeout: Operation timeout in seconds
        """
        start_time = time.time()
        
        # Poll for new file
        while True:
            pdf_files = glob.glob(os.path.join(output_dir, '*.pdf'))
            
            if len(pdf_files) > file_count:
                # New file detected
                if filename != '':
                    # Sort by creation time
                    pdf_files.sort(key=os.path.getctime, reverse=True)
                    last_file = pdf_files[0]
                    
                    # Ensure .pdf extension
                    if not filename.endswith('.pdf'):
                        filename += '.pdf'
                    
                    # Sanitize filename (remove invalid characters)
                    safe_filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
                    
                    # Rename file
                    target_path = os.path.join(output_dir, safe_filename)
                    os.rename(last_file, target_path)
                break
            
            # Check timeout
            if time.time() - start_time > timeout:
                raise TimeoutError(
                    f'Unable to rename file to {filename} within timeout'
                )

        if confirmation:
            self.logger.info(f'File {filename} created and saved successfully')

    def _check_small_files(self, output_dir):
        """
        Check for suspiciously small files (< 10KB).
        Demonstrates quality validation in automation.
        
        Args:
            output_dir: Directory to check
            
        Returns:
            list: Tuples of (filename, size) for small files
        """
        small_files = []
        pdf_files = glob.glob(os.path.join(output_dir, '*.pdf'))
        
        for pdf_file in pdf_files:
            try:
                file_size = os.path.getsize(pdf_file)
                if file_size < 10240:  # 10KB threshold
                    filename = os.path.basename(pdf_file)
                    small_files.append((filename, file_size))
            except OSError:
                continue
        
        return small_files

    def _extract_record_id_from_filename(self, filename):
        """
        Extract record ID from filename pattern: "Name_(ID).pdf"
        
        Args:
            filename: The file name to parse
            
        Returns:
            str: Extracted record ID or empty string
        """
        match = re.search(r'\((\d+)\)', filename)
        if match:
            return match.group(1)
        return ''

    def _get_problematic_records(self, skipped, small_files, generation_failed):
        """
        Aggregate all problematic records for retry.
        Excludes generation failures that shouldn't be retried.
        
        Args:
            skipped: Dict of skipped records
            small_files: List of small file tuples
            generation_failed: Dict of generation failures
            
        Returns:
            set: Record IDs to retry
        """
        problematic = set()
        
        # Add skipped records
        problematic.update(skipped.keys())
        
        # Add records with small files
        for filename, _ in small_files:
            record_id = self._extract_record_id_from_filename(filename)
            if record_id:
                problematic.add(record_id)
        
        # Remove generation failures (shouldn't retry)
        problematic.difference_update(generation_failed.keys())
        
        return problematic

    def _is_document_page(self, url):
        """
        Validate if URL is a document page.
        
        Args:
            url: URL to validate
            
        Returns:
            bool: True if valid document page
        """
        # For demo, accept Google URLs
        # Real implementation would check against expected document URLs
        url_lower = url.lower()
        
        # Check against base URLs
        for env, base_url in base_urls.items():
            domain = base_url.replace('https://', '').replace('http://', '')
            if domain.lower() in url_lower:
                return True
        
        return True  # For demo purposes

    def _log_processing_summary(self, total, processed, skipped,
                                generation_failed, small_files,
                                output_dir, task_mode):
        """
        Log comprehensive processing summary.
        Demonstrates detailed reporting for audit trails.
        """
        failed_count = len(skipped) + len(generation_failed)
        success_action = 'opened' if task_mode == 'open' else 'downloaded'
        
        self.logger.info(
            f'Processing completed - Successfully {success_action} '
            f'{processed - failed_count}/{total} records'
        )
        
        if skipped:
            self.logger.info(f'Skipped {len(skipped)} record(s):')
            for record_id, order_id in skipped.items():
                self.logger.info(f'  Record: {record_id}, Order: {order_id}')
        
        if generation_failed:
            self.logger.info(
                f'Generation failed for {len(generation_failed)} record(s):'
            )
            for record_id, order_id in generation_failed.items():
                self.logger.info(f'  Record: {record_id}, Order: {order_id}')
        
        if small_files and task_mode == 'download':
            self.logger.info(f'Found {len(small_files)} small file(s) (<10KB):')
            for filename, size in small_files:
                self.logger.info(f'  {filename} ({size} bytes)')
        
        if task_mode == 'download':
            self.logger.info(f'Output directory: {output_dir}')

    def _print_checkpoint_update(self, current, total, session_stats,
                                 total_skipped, total_failed,
                                 start_time, current_time, last_checkpoint,
                                 is_retry):
        """
        Print 30-minute checkpoint update with detailed statistics.
        Demonstrates progress monitoring for long-running operations.
        """
        # Calculate durations
        total_elapsed = current_time - start_time
        session_elapsed = current_time - last_checkpoint
        
        # Session metrics
        session_total = (session_stats['downloaded'] + 
                        session_stats['skipped'] + 
                        session_stats['failed'])
        session_avg = session_elapsed / session_total if session_total > 0 else 0
        
        # Overall metrics
        remaining = total - current
        overall_avg = total_elapsed / current if current > 0 else 0
        
        # ETA calculation
        eta_seconds = remaining * overall_avg
        eta_hours = eta_seconds / 3600
        eta_minutes = eta_seconds / 60
        
        # Format times
        total_hours = int(total_elapsed // 3600)
        total_minutes = int((total_elapsed % 3600) // 60)
        session_minutes = int(session_elapsed // 60)
        
        # Print report
        update_type = 'RETRY CHECKPOINT' if is_retry else '30-MINUTE CHECKPOINT'
        
        print('\n' + '='*70)
        print(f'  {update_type}  ')
        print('='*70)
        print(f'TIME: {total_hours}h {total_minutes}m elapsed | '
              f'Session: {session_minutes}m')
        print('='*70)
        
        print('\n--- PROGRESS ---')
        print(f'Processed: {current}/{total} ({current*100/total:.1f}%)')
        print(f'Remaining: {remaining} records')
        
        task_mode = config.get('task_mode', 'download')
        success_label = 'Opened' if task_mode == 'open' else 'Downloaded'
        
        print('\n--- SESSION STATISTICS (Last 30 minutes) ---')
        print(f'Total Processed: {session_total}')
        print(f'  ✓ {success_label}: {session_stats["downloaded"]}')
        print(f'  ✗ Skipped: {session_stats["skipped"]}')
        print(f'  ⚠ Generation Failed: {session_stats["failed"]}')
        print(f'Avg Time/Record: {session_avg:.1f} seconds')
        
        total_successful = current - total_skipped - total_failed
        print('\n--- OVERALL STATISTICS ---')
        print(f'Total {success_label}: {total_successful}')
        print(f'Total Skipped: {total_skipped}')
        print(f'Total Generation Failed: {total_failed}')
        print(f'Success Rate: {total_successful*100/current:.1f}%')
        print(f'Avg Time/Record: {overall_avg:.1f} seconds')
        
        print('\n--- TIME ESTIMATE ---')
        if eta_hours >= 1:
            print(f'Estimated Time Remaining: {eta_hours:.1f} hours')
        else:
            print(f'Estimated Time Remaining: {eta_minutes:.1f} minutes')
        
        print('='*70 + '\n')

    def _print_final_statistics(self, total, processed, skipped, failed,
                               start_time, end_time, is_retry):
        """
        Print final comprehensive statistics.
        Demonstrates executive-level reporting for completed operations.
        """
        total_elapsed = end_time - start_time
        successful = processed - skipped - failed
        avg_time = total_elapsed / processed if processed > 0 else 0
        
        # Format elapsed time
        hours = int(total_elapsed // 3600)
        minutes = int((total_elapsed % 3600) // 60)
        seconds = int(total_elapsed % 60)
        
        task_mode = config.get('task_mode', 'download')
        success_label = 'Opened' if task_mode == 'open' else 'Downloaded'
        
        report_type = 'FINAL RETRY STATISTICS' if is_retry else 'FINAL RUN STATISTICS'
        
        print('\n' + '='*70)
        print(f'  {report_type}  ')
        print('='*70)
        print(f'TOTAL TIME: {hours}h {minutes}m {seconds}s')
        print('='*70)
        
        print('\n--- FINAL RESULTS ---')
        print(f'Total Records: {total}')
        print(f'Processed: {processed}/{total} ({processed*100/total:.1f}%)')
        
        print('\n--- OVERALL STATISTICS ---')
        print(f'Total {success_label}: {successful}')
        print(f'Total Skipped: {skipped}')
        print(f'Total Generation Failed: {failed}')
        success_rate = successful*100/processed if processed > 0 else 0
        print(f'Success Rate: {success_rate:.1f}%')
        print(f'Avg Time/Record: {avg_time:.1f} seconds ({avg_time/60:.2f} minutes)')
        
        print('\n--- PERFORMANCE METRICS ---')
        if successful > 0:
            throughput = (successful / total_elapsed) * 3600
            print(f'Throughput: {throughput:.1f} records/hour')
        else:
            print(f'Throughput: 0.0 records/hour')
        
        print('='*70 + '\n')

    def _list_problematic_records(self, problematic_records):
        """
        List all problematic records in organized format.
        """
        if problematic_records:
            print('\n' + '='*60)
            print('PROBLEMATIC RECORDS (Skipped or Small Files):')
            print('='*60)
            for record_id in sorted(problematic_records):
                print(record_id)
            print('='*60)
        else:
            print('\n' + '='*60)
            print('All records processed successfully!')
            print('='*60)

    def _list_generation_failed_records(self, generation_failed):
        """
        List records where document generation failed.
        """
        if generation_failed:
            print('\n' + '='*60)
            print('RECORDS WITH GENERATION FAILURE:')
            print('These will NOT be retried automatically.')
            print('='*60)
            for record_id in sorted(generation_failed.keys()):
                print(record_id)
            print('='*60)

    def _export_urls_to_csv(self, urls_dict, session_num):
        """
        Export document URLs to CSV file.
        Demonstrates data export and audit trail generation.
        
        Args:
            urls_dict: Dict mapping record_id -> URL
            session_num: Session number for filename
        """
        if not urls_dict:
            self.logger.info(f'No URLs to export for session {session_num}')
            return
        
        try:
            # Get Downloads folder (cross-platform)
            downloads_folder = os.path.join(os.path.expanduser('~'), 'Downloads')
            
            # Create filename
            filename = f'document_urls_session_{session_num}.csv'
            filepath = os.path.join(downloads_folder, filename)
            
            # Write CSV
            with open(filepath, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['RECORD_ID', 'DOCUMENT_URL'])
                
                for record_id in sorted(urls_dict.keys()):
                    writer.writerow([record_id, urls_dict[record_id]])
            
            self.logger.info(
                f'Exported {len(urls_dict)} URLs to {filepath}'
            )
            print(f'\n✓ Exported session {session_num} URLs to: {filepath}\n')
            
        except Exception as e:
            self.logger.error(
                f'Failed to export URLs for session {session_num}: {str(e)}'
            )

