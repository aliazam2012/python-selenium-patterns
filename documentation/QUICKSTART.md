# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites Check

```bash
# Check Python version (need 3.7+)
python3 --version

# Check Chrome is installed
google-chrome --version  # Linux
# or check Chrome menu > About Google Chrome
```

## Setup (One-Time)

### 1. Install Python Dependencies

```bash
cd python-selenium-patterns
pip install -r requirements.txt
```

### 2. Download ChromeDriver

1. Check your Chrome version: Chrome menu > Help > About Google Chrome
2. Download matching ChromeDriver: https://chromedriver.chromium.org/downloads
3. Place in `drivers/` directory
4. Make executable (macOS/Linux):
   ```bash
   chmod +x drivers/chromedriver
   ```

## Run Your First Test

### Option 1: Test with Sample Data

```bash
python main.py -d -f input/sample_input.xlsx -o output/ -v
```

**Expected**: Opens Chrome, searches for 5 sample records, demonstrates automation patterns

### Option 2: Test with Your Data

1. Create Excel file with columns: `RECORD_ID`, `ORDER` (optional), `TREATMENT` (optional)
2. Run:
   ```bash
   python main.py -d -f your_file.xlsx -o output/ -v
   ```

## Understanding the Output

### Console Output

```
============================================================
CONFIGURATION SUMMARY
============================================================
Environment: production
Task Mode: download
...

Processing (1/5) - Record ID 1001
Searching for record: 1001
...
```

### 30-Minute Checkpoints

For long runs, you'll see progress reports:

```
======================================================================
  30-MINUTE CHECKPOINT  
======================================================================
TIME: 0h 30m elapsed | Session: 30m
...
```

### Final Statistics

```
======================================================================
  FINAL RUN STATISTICS  
======================================================================
Total Downloaded: 5
Success Rate: 100.0%
Throughput: 50.0 records/hour
...
```

## Common Commands

### Basic Download
```bash
python main.py -d -f input.xlsx -o output/
```

### With Verbose Logging
```bash
python main.py -d -f input.xlsx -o output/ -v
```

### Headless Mode (No Browser Window)
```bash
python main.py -d -f input.xlsx -o output/ --headless
```

### Open Mode (Verify Without Download)
```bash
python main.py -d -f input.xlsx -o output/ -m open -v
```

### Different Environment
```bash
python main.py -d -f input.xlsx -o output/ -e staging -v
```

## Files Generated

### 1. Downloaded Documents
- **Location**: `output/` directory
- **Format**: `Record_[ID]_([ID]).pdf`

### 2. Log File
- **Location**: `automation.log`
- **Contains**: Detailed debug information

### 3. URL Exports
- **Location**: `~/Downloads/document_urls_session_[N].csv`
- **Contains**: Record IDs and document URLs
- **Frequency**: Every 30 minutes

## Troubleshooting

### ChromeDriver Not Found
```bash
# Make sure file is in correct location
ls drivers/chromedriver

# Make executable (macOS/Linux)
chmod +x drivers/chromedriver
```

### Permission Error on macOS
If you see "chromedriver cannot be opened because the developer cannot be verified":
1. System Preferences > Security & Privacy
2. Click "Allow Anyway" for chromedriver

### Module Not Found
```bash
pip install -r requirements.txt
```

## Running Tests

The framework includes a comprehensive test suite with 80+ tests.

### Quick Test Run

```bash
# Install test dependencies
pip install pytest pytest-cov pytest-mock

# Run all tests
pytest tests/ -v

# Or use the test runner
./run_tests.sh all
```

### Test Coverage

```bash
# Generate coverage report
./run_tests.sh coverage

# View report
open htmlcov/index.html
```

### Test Categories

- **Data Validation** (12 tests): Input parsing, validation
- **Success Scenarios** (18 tests): Happy path execution
- **Failure Scenarios** (20 tests): Error handling
- **Infrastructure** (30 tests): System setup

See `tests/README.md` for complete testing documentation.

---

## Next Steps

1. **Read Full Documentation**: See `README.md` for comprehensive guide
2. **Run Tests**: Validate setup with `./run_tests.sh all`
3. **Review Test Suite**: Check `tests/` directory for examples
4. **Customize for Your Use Case**: Modify page objects in `page_objects/`
5. **Add Your Tests**: Extend test suite for your customizations
6. **Scale Up**: Process larger datasets, add parallel processing

## Support

Check `README.md` for:
- Detailed architecture explanation
- All command-line options
- Error handling patterns
- Adaptation guide for real applications

---

**Ready to go!** Start with `python main.py -d -f input/sample_input.xlsx -o output/ -v`

