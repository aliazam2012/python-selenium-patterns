# Architecture Documentation

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         main.py                             │
│                    (CLI Entry Point)                        │
│  • Argument parsing                                         │
│  • Configuration validation                                 │
│  • Bot selection and initialization                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      bots/ (Bot Layer)                      │
│                 Specialized Automation Bots                 │
│                                                             │
│  ┌──────────────────────────────────────────────────┐       │
│  │        bot_document_processor.py                 │       │
│  │       (Document Processing Bot)                  │       │
│  │  • Batch processing orchestration                │       │
│  │  • Two-phase retry logic                         │       │
│  │  • Progress tracking & reporting                 │       │
│  │  • Error aggregation & categorization            │       │
│  │  • Statistics calculation                        │       │
│  └──────────────────────────────────────────────────┘       │
│                                                             │
│  [Additional bots can be added here]                        │
└───┬─────────────────────┬──────────────────────┬────────────┘
    │                     │                      │
    ▼                     ▼                      ▼
┌────────────┐   ┌─────────────────┐   ┌──────────────────┐
│ automation │   │   page_objects  │   │     config.py    │
│  _base.py  │   │   (POM Layer)   │   │ (Configuration)  │
│            │   │                 │   │                  │
│ • Browser  │   │ • base_page     │   │ • Environments   │
│   lifecycle│   │ • search_page   │   │ • URL routing    │
│ • Logging  │   │ • document_page │   │ • Constants      │
│ • Cleanup  │   │                 │   │ • Credentials    │
└────────────┘   └─────────────────┘   └──────────────────┘
```

## Component Responsibilities

### 1. Entry Point Layer (`main.py`)

**Purpose**: CLI interface and application bootstrapping

**Responsibilities**:
- Parse command-line arguments
- Validate input files and directories
- Configure application based on environment
- Initialize processing engine
- Handle top-level exceptions

**Key Functions**:
```python
setup_command_line_parser()    # Configure argparse
validate_arguments()           # Input validation
configure_application()        # Setup config
main()                         # Entry point
```

### 2. Bot Layer (`bots/`)

**Purpose**: Specialized automation bots for different tasks

All bots inherit from `AutomationBot` base class and implement specific functionality.

#### Document Processor Bot (`bots/bot_document_processor.py`)

**Purpose**: Batch document processing and download automation

**Responsibilities**:
- Parse Excel input files
- Orchestrate batch processing
- Implement two-phase retry logic
- Track progress and statistics
- Generate reports and exports
- Coordinate page object interactions

**Key Methods**:
```python
process_documents_batch()      # Main workflow
parse_input_file()             # Excel parsing
process_records()              # Batch processing loop
_navigate_to_document()        # Navigation logic
_download_document()           # Download handling
_check_small_files()           # Quality validation
_print_checkpoint_update()     # Progress reporting
_export_urls_to_csv()          # Audit trail generation
```

**Processing Flow**:
```
Input File
    ↓
Parse & Validate
    ↓
Phase 1: Process All Records
    ├─ Search for record
    ├─ Navigate to document
    ├─ Download/Verify
    ├─ Track errors
    └─ Update statistics
    ↓
Identify Problematic Records
    ↓
Phase 2: Retry Problematic Records
    ├─ Extended timeouts
    ├─ Same workflow
    └─ Final error tracking
    ↓
Generate Reports
```

### 3. Automation Base (`automation_base.py`)

**Purpose**: Browser lifecycle and common utilities

**Responsibilities**:
- WebDriver initialization with optimized settings
- Logging configuration (console + file)
- Resource cleanup (context manager)
- Browser window management
- URL validation

**Key Methods**:
```python
_setup_logging()               # Configure loggers
_setup_driver()                # Initialize WebDriver
close_tab_and_return_to_main() # Window management
is_url_valid()                 # URL validation
cleanup()                      # Resource cleanup
__enter__/__exit__()           # Context manager
```

**WebDriver Configuration**:
```python
# Performance optimizations
--disable-gpu
--no-sandbox
--disable-dev-shm-usage

# Download settings
plugins.always_open_pdf_externally: True
download.prompt_for_download: False
```

### 4. Page Object Model (`page_objects/`)

**Purpose**: Web page interaction abstraction

**Design Pattern**: Page Object Model (POM)
- Encapsulates page structure
- Provides clean API for page interactions
- Separates test logic from UI logic
- Improves maintainability

#### `base_page.py`

**Purpose**: Common web automation utilities

**Provides**:
```python
find_element()                 # Explicit wait + find
find_elements()                # Find multiple elements
click()                        # Click with wait
input_text()                   # Input with clear
get_text()                     # Extract text
is_element_present()           # Check existence
wait_for_page_load()           # Wait for ready state
switch_to_new_window()         # Window switching
```

#### `search_page.py`

**Purpose**: Search functionality abstraction

**Methods**:
```python
search_record(record_id)       # Search by ID
navigate_to_search_page(url)   # Navigation
```

#### `document_page.py`

**Purpose**: Document interaction abstraction

**Methods**:
```python
navigate_to_document_view()    # Multi-step navigation
find_document_link()           # Locate document link
```

### 5. Configuration (`config.py`)

**Purpose**: Centralized configuration management

**Sections**:

1. **Credentials**: Secure credential storage config
2. **Environments**: Multi-environment URL mapping
3. **Page URLs**: Route definitions
4. **Constants**: System-wide constants
5. **Runtime Config**: Command-line configurable options

**Pattern**: Global configuration dictionary
```python
config = {
    'file': '',                # Runtime
    'output': '',              # Runtime
    'task_mode': 'download',   # Configurable
    'language': 'default',     # Configurable
    'environment': 'production'# Configurable
}
```

## Data Flow

### 1. Input Processing

```
Excel File
    ↓
pandas.read_excel()
    ↓
DataFrame
    ↓
Column Detection (RECORD_ID, ORDER, TREATMENT)
    ↓
Validation (skip missing data)
    ↓
Dictionary: {record_id: [order_id, treatment_id]}
```

### 2. Record Processing

```
Record Dictionary
    ↓
For Each Record:
    ↓
    Search Page → Find Record
    ↓
    Document Page → Navigate to Document
    ↓
    WebDriver → Download/Verify
    ↓
    File System → Rename & Validate
    ↓
    Statistics Tracker → Update Metrics
    ↓
    Error Handler → Categorize Issues
    ↓
    Continue or Retry
```

### 3. Error Handling Flow

```
Operation
    ↓
Try:
    Execute Operation
    ↓
    Success? → Update Success Stats
Except TimeoutException:
    Log Error → Add to Skipped
Except NavigationError:
    Log Error → Add to Skipped
Except GenerationError:
    Log Error → Add to Failed (no retry)
Finally:
    Cleanup Resources
    Update Progress
```

## Error Categories

### 1. Skipped Records
**Cause**: Temporary issues
- Network timeouts
- Page load failures
- Navigation errors

**Handling**: Retry in Phase 2

### 2. Generation Failed
**Cause**: Server-side issues
- Document not ready
- Generation error (retryCount in URL)

**Handling**: Report but don't retry

### 3. Small Files
**Cause**: Incomplete downloads
- File < 10KB

**Handling**: Delete and retry in Phase 2

## Statistics Tracking

### Session Statistics (30-minute windows)
```python
session_stats = {
    'downloaded': 0,
    'skipped': 0,
    'failed': 0,
    'start_record': 0
}
```

### Overall Statistics
- Total records processed
- Success count
- Failure counts by category
- Average time per record
- Throughput (records/hour)
- Success rate percentage
- ETA calculation

### Calculation Examples

**Success Rate**:
```python
success_rate = (total_downloaded / total_processed) * 100
```

**Throughput**:
```python
throughput = (total_successful / total_elapsed_seconds) * 3600
```

**ETA**:
```python
eta_seconds = records_remaining * overall_avg_time_per_record
```

## Extensibility Points

### 1. Adding New Page Objects

```python
from page_objects.base_page import BasePage

class NewPage(BasePage):
    # Define locators
    ELEMENT_LOCATOR = (By.ID, "element-id")
    
    # Implement page-specific methods
    def perform_action(self):
        self.click(self.ELEMENT_LOCATOR)
```

### 2. Adding New Processing Modes

```python
# In document_processor.py
task_mode = config.get('task_mode')

if task_mode == 'download':
    self._download_document()
elif task_mode == 'open':
    self._verify_document()
elif task_mode == 'new_mode':  # Add your mode
    self._your_new_method()
```

### 3. Adding New Error Categories

```python
# Track new category
new_category_errors = {}

# Add to problematic records logic
def _get_problematic_records(self, skipped, small_files, 
                             generation_failed, new_category):
    problematic = set()
    problematic.update(skipped.keys())
    # Add logic for new category
    problematic.update(new_category.keys())
    return problematic
```

### 4. Adding New Reporting

```python
def _print_custom_report(self, data):
    """Add custom reporting logic"""
    print('\n' + '='*70)
    print('  CUSTOM REPORT  ')
    print('='*70)
    # Your reporting logic
    print('='*70 + '\n')
```

## Performance Considerations

### 1. Implicit vs Explicit Waits
- **Used**: Explicit waits with WebDriverWait
- **Why**: More reliable, handles dynamic content
- **Where**: All page object interactions

### 2. Batch Processing
- **Chunk Size**: Configurable (default: 50)
- **Checkpoints**: 30-minute intervals
- **Memory**: Process one record at a time
- **I/O**: Asynchronous file operations possible

### 3. Browser Performance
```python
# Optimizations applied:
chrome_options.add_argument('--disable-gpu')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')
```

### 4. Parallel Processing (Future)
```python
# Potential enhancement
from multiprocessing import Pool

with Pool(processes=4) as pool:
    results = pool.map(process_record, record_list)
```

## Security Considerations

### 1. Credential Management
- Supports multiple storage methods
- Keychain integration (macOS)
- Environment variables
- Secure file storage

### 2. Input Validation
- File existence checks
- Directory permissions
- Excel schema validation
- URL validation

### 3. Error Messages
- No sensitive data in logs
- Sanitized file names
- Generic error messages

## Testing Strategy

### Unit Tests (Future)
```python
# Test page objects
def test_search_page_search_record():
    mock_driver = Mock()
    page = SearchPage(mock_driver)
    result = page.search_record('1001')
    assert result['id'] == '1001'

# Test processing logic
def test_parse_input_file():
    processor = DocumentProcessor()
    result = processor.parse_input_file('test.xlsx')
    assert len(result) > 0
```

### Integration Tests (Future)
```python
def test_end_to_end_processing():
    processor = DocumentProcessor(environment='qa')
    processor.process_documents_batch()
    # Verify outputs, statistics, etc.
```

## Deployment Considerations

### Requirements
- Python 3.7+
- Chrome/Chromium browser
- ChromeDriver (matching version)
- Write permissions for output directory

### Testing Requirements
```bash
# Install production dependencies
pip install -r requirements.txt

# Install test dependencies (optional)
pip install pytest pytest-cov pytest-mock
```

### Environment Variables
```bash
export AUTOMATION_ENV=production
export OUTPUT_DIR=/data/output
export HEADLESS_MODE=true
```

### Pre-deployment Testing
```bash
# Run full test suite
pytest tests/ -v

# Verify coverage meets threshold
pytest tests/ --cov=. --cov-report=term --cov-report=html

# Check coverage threshold
coverage report --fail-under=85

# Run quick smoke tests
./run_tests.sh quick
```

### Docker Support (Future)
```dockerfile
FROM python:3.9-slim

# Install Chrome and ChromeDriver
RUN apt-get update && apt-get install -y chromium chromium-driver

# Install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application
COPY . /app
WORKDIR /app

# Run tests as part of build
RUN pytest tests/ -v

CMD ["python", "main.py"]
```

## Monitoring and Observability

### Logging Levels
- **DEBUG**: Detailed element interactions, waits
- **INFO**: Record processing, navigation steps
- **WARNING**: Skipped records, retries
- **ERROR**: Failures, exceptions

### Metrics Collected
- Processing rate (records/hour)
- Success rate (%)
- Error categories and counts
- Average processing time
- ETA calculations

### Audit Trail
- CSV exports of all processed records
- Full debug logs in automation.log
- Console progress updates
- Final statistics report

---

**Architecture designed for**: Scalability, Maintainability, Reliability, Extensibility

