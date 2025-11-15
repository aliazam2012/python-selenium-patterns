"""
Configuration management for Web Form Automation Framework
Demonstrates centralized configuration pattern for enterprise automation
"""

# Credential storage configuration
credentials = {
    'is_credentials_configured': True,
    'username': 'demo_user',
    # Support for multiple secure storage methods
    'password_storage_method': 'keychain',  # or 'env', 'file'
    'keychain_service_name': 'web_automation',
    'password_storage_path': ''
}

# Multi-environment support
base_urls = {
    'production': 'https://www.google.com',
    'staging': 'https://www.google.com',
    'qa': 'https://www.google.com',
    'dev': 'https://www.google.com'
}

# Page routing configuration
page_urls = {
    'SearchPage': '/search',
    'DocumentPage': '/search?q=document',
    'HomePage': '/'
}

# Runtime URLs (populated dynamically)
urls = {}

# System constants
constants = {
    'console_logging_level': 'DEBUG',
    'file_logging_level': 'INFO',
    'log_file_path': 'automation.log',
    'webdriver_path_mac': 'drivers/chromedriver',
    'webdriver_path_windows': 'drivers/chromedriver.exe',
    
    # Batch processing configuration
    'batch_processing_chunk_size': 50,
    'pause_interval_between_items': 2,  # in seconds
    'pause_interval_submit': 5,  # in seconds
    
    # Timeout configurations for different scenarios
    'timeouts': {
        'FAST': 5,
        'NORMAL': 10,
        'SLOW': 30,
        'VERY_SLOW': 60
    },
    
    # Retry configuration
    'max_retry_attempts': 3,
    'retry_delay_seconds': 5
}

# Command line interface configuration
config = {
    'file': '',  # Input file path
    'output': '',  # Output directory
    'task_mode': 'download',  # 'open' or 'download'
    'language': 'default',  # Language preference
    'environment': 'production'  # Target environment
}

