#!/usr/bin/env python3
"""
Web Document Automation Framework - Main Entry Point
Command-line interface for batch document processing automation

Demonstrates:
- Clean CLI design with argparse
- Multi-mode operation support
- Environment configuration
- Error handling and validation
"""

from optparse import OptionParser
from bots.bot_document_processor import DocumentProcessor
from getpass import getpass
from config import config, constants, base_urls, page_urls
import os
import sys


def setup_command_line_parser():
    """
    Configure command-line argument parser.
    Demonstrates professional CLI design patterns.
    
    Returns:
        OptionParser: Configured parser instance
    """
    parser = OptionParser(
        usage="%prog [options]",
        description="Web Document Automation Framework - Batch document processing"
    )
    
    # Operation mode
    parser.add_option(
        "-d", "--download",
        dest='download',
        action='store_true',
        help='Enable document processing mode'
    )
    
    # Input/Output
    parser.add_option(
        "-f", "--file",
        dest='file',
        action='store',
        help='Path to input Excel file with record data (Required)'
    )
    
    parser.add_option(
        "-o", "--output",
        dest='output',
        action='store',
        help='Output directory for downloaded files (Required)'
    )
    
    # Configuration
    parser.add_option(
        "-e", "--env",
        dest='env',
        action='store',
        default='production',
        help='Target environment: production, staging, qa, dev (Default: production)'
    )
    
    parser.add_option(
        "-m", "--mode",
        dest='mode',
        action='store',
        default='download',
        help='Task mode: download or open (Default: download)'
    )
    
    parser.add_option(
        "-l", "--language",
        dest='language',
        action='store',
        default='default',
        help='Language preference: default or english (Default: default)'
    )
    
    # Execution options
    parser.add_option(
        "-v", "--verbose",
        dest='verbose',
        action='store_true',
        help='Enable verbose logging and confirmation prompts'
    )
    
    parser.add_option(
        "--headless",
        dest='headless',
        action='store_true',
        help='Run browser in headless mode'
    )
    
    return parser


def validate_arguments(options, parser):
    """
    Validate command-line arguments.
    Demonstrates input validation best practices.
    
    Args:
        options: Parsed options from parser
        parser: Parser instance for error reporting
    """
    # Check operation mode
    if not options.download:
        parser.error('Please specify operation mode (-d/--download)')
    
    # Check input file
    if not options.file:
        parser.error('Please specify input file (-f/--file)')
    
    if not os.path.exists(options.file):
        parser.error(f'Input file not found: {options.file}')
    
    # Check output directory
    if not options.output:
        parser.error('Please specify output directory (-o/--output)')
    
    if not os.path.exists(options.output):
        try:
            os.makedirs(options.output)
            print(f'Created output directory: {options.output}')
        except Exception as e:
            parser.error(f'Cannot create output directory: {str(e)}')
    
    # Validate environment
    valid_envs = list(base_urls.keys())
    if options.env not in valid_envs:
        parser.error(
            f'Invalid environment: {options.env}. '
            f'Valid options: {", ".join(valid_envs)}'
        )
    
    # Validate task mode
    if options.mode not in ['download', 'open']:
        parser.error(
            f'Invalid mode: {options.mode}. '
            f'Valid options: download, open'
        )
    
    # Validate language
    if options.language not in ['default', 'english']:
        parser.error(
            f'Invalid language: {options.language}. '
            f'Valid options: default, english'
        )


def configure_application(options):
    """
    Configure application based on command-line options.
    Demonstrates configuration management patterns.
    
    Args:
        options: Parsed command-line options
    """
    # Update config
    config['file'] = os.path.abspath(options.file)
    config['output'] = os.path.abspath(options.output)
    config['task_mode'] = options.mode
    config['language'] = options.language
    config['environment'] = options.env
    
    # Initialize URL routing
    base_url = base_urls[options.env]
    for page_name, path in page_urls.items():
        from config import urls
        urls[page_name] = base_url + path
    
    # Print configuration summary
    if options.verbose:
        print("\n" + "="*60)
        print("CONFIGURATION SUMMARY")
        print("="*60)
        print(f"Environment: {options.env}")
        print(f"Task Mode: {options.mode}")
        print(f"Language: {options.language}")
        print(f"Input File: {config['file']}")
        print(f"Output Directory: {config['output']}")
        print(f"Verbose Logging: {options.verbose}")
        print(f"Headless Mode: {options.headless}")
        print("="*60 + "\n")


def main():
    """
    Main entry point for the application.
    Demonstrates clean application architecture and error handling.
    """
    # Parse arguments
    parser = setup_command_line_parser()
    (options, args) = parser.parse_args()
    
    # Validate arguments
    try:
        validate_arguments(options, parser)
    except SystemExit:
        raise
    except Exception as e:
        parser.error(f'Validation error: {str(e)}')
    
    # Configure application
    configure_application(options)
    
    # Confirmation prompt
    if options.verbose:
        response = input(
            "Configuration loaded. Press ENTER to continue or 'N' to abort: "
        ).strip().upper()
        if response == 'N':
            print("Operation aborted by user")
            sys.exit(0)
    
    # Execute automation
    print("\n" + "="*60)
    print("STARTING AUTOMATION")
    print("="*60 + "\n")
    
    try:
        # Execute appropriate bot based on mode
        if options.download:
            from bots.bot_document_processor import DocumentProcessor
            
            processor = DocumentProcessor(
                environment=options.env,
                headless=options.headless
            )
            
            # Run batch processing
            processor.process_documents_batch(confirmation=options.verbose)
            processor.cleanup()
        
        elif options.transfer:
            from bots.bot_transfer import TransferBot, TransferTask
            
            # Create transfer task
            task = TransferTask()
            task.file_path = config['file']
            task.record_id_header = 'RECORD_ID'  # Default column name
            task.source_user_header = 'SOURCE_USER'
            task.target_user_header = 'TARGET_USER'
            task.location_header = 'LOCATION'  # Optional
            
            # Initialize bot
            bot = TransferBot(
                environment=options.env,
                headless=options.headless
            )
            
            # Run batch transfer
            bot.perform_batch_transfer_from_file(task, confirmation=options.verbose)
        
        print("\n" + "="*60)
        print("AUTOMATION COMPLETED SUCCESSFULLY")
        print("="*60 + "\n")
        
    except KeyboardInterrupt:
        print("\n\nOperation interrupted by user")
        sys.exit(1)
        
    except Exception as e:
        print(f"\n\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()

