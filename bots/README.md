# Bots Module

This directory contains specialized automation bots for different tasks. Each bot inherits from the `AutomationBot` base class and implements specific functionality.

## Architecture

```
bots/
├── __init__.py                           # Package initialization
├── README.md                             # This file (general bot architecture)
├── bot_document_processor.py             # Document processing bot
├── DOCUMENT_PROCESSOR_README.md          # Document processor quick reference
├── bot_transfer.py                       # Transfer bot
└── TRANSFER_BOT_README.md                # Transfer bot quick reference
```

## Bot Structure

Each bot follows this pattern:

```python
from automation_base import AutomationBot

class SpecificBot(AutomationBot):
    """
    Specialized bot for specific task.
    Inherits browser management, logging, and cleanup from base.
    """
    
    def __init__(self, environment='production', headless=False):
        super().__init__(environment, headless)
        # Bot-specific initialization
    
    def perform_task(self, confirmation=False):
        """Main task execution method"""
        # Task-specific logic
        pass
```

## Available Bots

### 1. DocumentProcessor (`bot_document_processor.py`)

**Purpose**: Batch document processing and download automation

**Key Features**:
- Excel input parsing
- Batch processing with progress tracking
- Two-phase retry logic
- Quality validation
- Statistics and reporting

**Usage**:
```python
from bots.bot_document_processor import DocumentProcessor

processor = DocumentProcessor(environment='production')
processor.process_documents_batch(confirmation=True)
```

**Command Line**:
```bash
python main.py -d -f input/sample_input_document_processor.xlsx -o output/ -v
```

**Quick Reference**: See [DOCUMENT_PROCESSOR_README.md](DOCUMENT_PROCESSOR_README.md)

**Full Documentation**: See [../documentation/DOCUMENT_PROCESSOR.md](../documentation/DOCUMENT_PROCESSOR.md)

---

### 2. TransferBot (`bot_transfer.py`)

**Purpose**: Batch record transfer automation between users

**Key Features**:
- Excel input parsing with flexible grouping
- Intelligent record grouping by source/target/location
- Chunked processing for large datasets
- Progress tracking and error handling
- Multi-step form automation

**Usage**:
```python
from bots.bot_transfer import TransferBot, TransferTask

# From file
task = TransferTask()
task.file_path = 'transfer_data.xlsx'
task.record_id_header = 'RECORD_ID'
task.source_user_header = 'SOURCE_USER'
task.target_user_header = 'TARGET_USER'

bot = TransferBot(environment='production')
bot.perform_batch_transfer_from_file(task, confirmation=True)

# Direct transfer
bot.transfer_records(
    source_user='user1',
    target_user='user2',
    record_ids=['R1', 'R2', 'R3'],
    confirmation=True
)
```

**Command Line**:
```bash
python main.py -t -f input/sample_input_transfer_bot.xlsx -v
```

**Input File Format**:
```
RECORD_ID | SOURCE_USER | TARGET_USER | LOCATION (optional)
----------|-------------|-------------|--------------------
R1001     | user_101    | user_201    | loc_A
R1002     | user_101    | user_201    | loc_A
R1003     | user_102    | user_202    | loc_B
```

**Quick Reference**: See [TRANSFER_BOT_README.md](TRANSFER_BOT_README.md)

**Full Documentation**: See [../documentation/TRANSFER_BOT.md](../documentation/TRANSFER_BOT.md)

## Adding New Bots

To add a new bot to the framework:

### 1. Create Bot File

Create `bots/bot_your_task.py`:

```python
"""
Your Task Bot
Description of what this bot does
"""

from automation_base import AutomationBot
from page_objects.search_page import SearchPage
# Import other required page objects


class YourTaskBot(AutomationBot):
    """
    Bot for performing your specific task.
    """
    
    def __init__(self, environment='production', headless=False):
        super().__init__(environment, headless)
        self.logger.info(f"YourTaskBot initialized for {environment}")
    
    def perform_your_task(self, input_data, confirmation=False):
        """
        Main task execution method.
        
        Args:
            input_data: Input data for the task
            confirmation: Enable verbose logging
        """
        try:
            # Task logic here
            if confirmation:
                self.logger.info("Starting task...")
            
            # Use page objects
            search_page = SearchPage(self.driver)
            # ... implement task logic
            
            if confirmation:
                self.logger.info("Task completed successfully")
        
        except Exception as e:
            self.logger.error(f"Task failed: {str(e)}")
            raise
        
        finally:
            self.cleanup()
```

### 2. Update main.py

Add command-line option and execution:

```python
# In set_command_line_parser()
parser.add_option("-y", "--yourtask", dest='yourtask',
                  action='store_true',
                  help='Use mode for your task')

# In _main()
if option.yourtask:
    YourTaskBot(env=env).perform_your_task(confirmation=verbose)
```

### 3. Add Tests

Create `tests/test_bot_your_task.py`:

```python
"""
Tests for Your Task Bot
"""

import pytest
from unittest.mock import Mock, patch
from bots.bot_your_task import YourTaskBot


class TestYourTaskBot:
    """Test suite for YourTaskBot"""
    
    def test_initialization(self):
        """TEST: Bot initializes correctly"""
        with patch('automation_base.webdriver.Chrome'):
            bot = YourTaskBot(environment='production')
            assert bot.environment == 'production'
            bot.cleanup()
    
    def test_perform_task_success(self, mock_driver):
        """TEST: Task executes successfully"""
        # Test implementation
        pass
```

### 4. Update Documentation

- Add bot description to `README.md`
- Add usage examples to `QUICKSTART.md`
- Document bot architecture in `ARCHITECTURE.md`

## Bot Best Practices

### 1. Inheritance
- Always inherit from `AutomationBot`
- Call `super().__init__()` in constructor
- Use inherited logger, driver, cleanup

### 2. Error Handling
- Use try-except-finally blocks
- Log errors with context
- Always call `cleanup()` in finally

### 3. Logging
- Use inherited logger
- Log at appropriate levels (DEBUG, INFO, WARNING, ERROR)
- Include context in log messages

### 4. Resource Management
- Use inherited `cleanup()` method
- Close browser windows properly
- Handle file operations safely

### 5. Testing
- Create dedicated test file for each bot
- Test success scenarios
- Test failure scenarios
- Mock external dependencies

## Example: Multiple Bots in One Project

```python
# main.py with multiple bots

def _main():
    parser = set_command_line_parser()
    (option, args) = parser.parse_args()
    
    # Determine which bot to run
    if option.download:
        from bots.bot_document_processor import DocumentProcessor
        bot = DocumentProcessor(env=env)
        bot.process_documents_batch(confirmation=verbose)
    
    elif option.transfer:
        from bots.bot_transfer import TransferBot
        bot = TransferBot(env=env)
        bot.transfer_records(confirmation=verbose)
    
    elif option.create:
        from bots.bot_create import CreateBot
        bot = CreateBot(env=env)
        bot.create_records(confirmation=verbose)
```

## Bot Communication

Bots can share data through:

### 1. Configuration Files
```python
from config import config
result = config.get('shared_data')
```

### 2. CSV/Excel Files
```python
# Bot 1 exports
df.to_csv('bot1_output.csv')

# Bot 2 imports
df = pd.read_csv('bot1_output.csv')
```

### 3. Database (Future)
```python
# Shared database for bot coordination
```

## Bot Execution Modes

### Sequential Execution
```bash
# Run bots one after another
python main.py -d -f input.xlsx -o output/
python main.py -t -f output/results.xlsx
```

### Parallel Execution (Future)
```python
from multiprocessing import Process

def run_bot1():
    bot1 = Bot1()
    bot1.execute()

def run_bot2():
    bot2 = Bot2()
    bot2.execute()

if __name__ == '__main__':
    p1 = Process(target=run_bot1)
    p2 = Process(target=run_bot2)
    p1.start()
    p2.start()
    p1.join()
    p2.join()
```

---

## Current Bots Status

| Bot | Status | Tests | Quick Ref | Full Doc |
|-----|--------|-------|-----------|----------|
| **DocumentProcessor** | ✅ Complete | 80+ tests | [DOCUMENT_PROCESSOR_README.md](DOCUMENT_PROCESSOR_README.md) | [DOCUMENT_PROCESSOR.md](../documentation/DOCUMENT_PROCESSOR.md) |
| **TransferBot** | ✅ Complete | 15+ tests | [TRANSFER_BOT_README.md](TRANSFER_BOT_README.md) | [TRANSFER_BOT.md](../documentation/TRANSFER_BOT.md) |
| *More bots can be added* | 🔄 Ready | - | Follow the pattern | - |

---

**This modular bot architecture allows easy addition of new automation tasks while maintaining code quality and reusability.**

