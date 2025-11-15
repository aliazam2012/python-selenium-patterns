# Transfer Bot - Quick Reference

## Overview

The Transfer Bot automates batch record transfers between users. It reads transfer instructions from Excel files, groups records intelligently, and processes them in chunks with full error handling and progress tracking.

---

## Quick Start

### 1. Prepare Input File

Create an Excel file with these columns:

```
RECORD_ID    | SOURCE_USER | TARGET_USER | LOCATION (optional)
-------------|-------------|-------------|-------------------
R1001        | user_101    | user_201    | loc_A
R1002        | user_101    | user_201    | loc_A
R1003        | user_102    | user_202    | loc_B
```

### 2. Run Transfer

```bash
python main.py -t -f your_transfer_file.xlsx -v
```

---

## Command Line Options

```bash
python main.py -t [options]

Required:
  -t, --transfer      Enable transfer mode
  -f, --file FILE     Input Excel file

Optional:
  -v, --verbose       Enable verbose logging
  -e, --env ENV       Environment (production/staging/qa/dev)
  --headless          Run browser in headless mode
```

---

## Input File Format

### Required Columns
- **RECORD_ID**: Identifier for records to transfer

### Optional Columns (for grouping)
- **SOURCE_USER**: User/account records are coming from
- **TARGET_USER**: User/account records are going to
- **LOCATION**: Location/site identifier

### Flexible Column Names

You can customize column names in code:

```python
task = TransferTask()
task.record_id_header = 'YOUR_ID_COLUMN'      # Default: 'RECORD_ID'
task.source_user_header = 'YOUR_SOURCE_COL'   # Default: 'SOURCE_USER'
task.target_user_header = 'YOUR_TARGET_COL'   # Default: 'TARGET_USER'
task.location_header = 'YOUR_LOCATION_COL'    # Default: 'LOCATION'
```

---

## How It Works

### 1. Grouping

Records are automatically grouped by:
- Source user
- Target user  
- Location (if provided)

**Example**:
```
Input: 6 records with 2 source users, 2 target users, 2 locations
Output: 4 groups to process separately
```

### 2. Chunking

Each group is split into chunks (default: 50 records per chunk)

**Why?** Large transfers are processed in manageable batches

### 3. Processing

For each chunk:
1. Navigate to transfer page
2. Add records to transfer
3. Set target user and location
4. Submit transfer
5. Log results

### 4. Error Handling

- **Skipped Records**: Logged and reported
- **Failed Chunks**: Option to continue or abort
- **Progress Tracking**: Real-time updates

---

## Examples

### Example 1: Basic Transfer

```bash
python main.py -t -f transfers.xlsx -v
```

Output:
```
Starting batch transfer task:
  file_path: 'transfers.xlsx'
  record_id_header: 'RECORD_ID'
  source_user_header: 'SOURCE_USER'
  target_user_header: 'TARGET_USER'

Loaded 10 records from file
Records grouped by: ['source_user', 'target_user']
Total groups: 2

Processing Group 1/2
  Source User: user_101
  Target User: user_201
  Records: 5

Processing chunk 1/1 (5 records)
Adding 5 records to transfer
Setting target user: user_201
Submitting transfer...
Transfer result: SUCCESS
Chunk 1 completed successfully

Batch transfer completed successfully!
Total groups processed: 2
Total records: 10
```

### Example 2: With Headless Mode

```bash
python main.py -t -f transfers.xlsx --headless
```

Runs without visible browser window (useful for servers/automation).

### Example 3: Different Environment

```bash
python main.py -t -f transfers.xlsx -e staging -v
```

Runs against staging environment instead of production.

---

## Programmatic Usage

### From Excel File

```python
from bots.bot_transfer import TransferBot, TransferTask

# Create task
task = TransferTask()
task.file_path = 'transfers.xlsx'
task.record_id_header = 'RECORD_ID'
task.source_user_header = 'SOURCE_USER'
task.target_user_header = 'TARGET_USER'
task.location_header = 'LOCATION'

# Run transfer
bot = TransferBot(environment='production')
bot.perform_batch_transfer_from_file(task, confirmation=True)
```

### Direct Transfer (No File)

```python
from bots.bot_transfer import TransferBot

bot = TransferBot(environment='production')

# Transfer specific records
bot.transfer_records(
    source_user='user_101',
    target_user='user_201',
    record_ids=['R1001', 'R1002', 'R1003'],
    location='loc_A',
    confirmation=True
)
```

---

## Configuration

### Chunk Size

Modify in `config.py`:

```python
constants = {
    'batch_processing_chunk_size': 50,  # Records per chunk
}
```

### Timeouts

```python
constants = {
    'timeouts': {
        'FAST': 5,
        'NORMAL': 10,
        'SLOW': 30
    }
}
```

---

## Troubleshooting

### Records Not Found

**Problem**: Some records skipped

**Solutions**:
- Verify record IDs are correct
- Check source user has access to records
- Review log file for specific errors

### Transfer Fails

**Problem**: Transfer submission fails

**Solutions**:
- Check target user exists
- Verify location is valid (if used)
- Review browser console for errors
- Try with verbose mode (-v) for details

### All Records Skipped

**Problem**: No records added to transfer

**Solutions**:
- Verify source user is correct
- Check record IDs format
- Ensure records belong to source user

---

## Testing

### Run Tests

```bash
# All transfer bot tests
pytest tests/test_bot_transfer.py -v

# Specific test
pytest tests/test_bot_transfer.py::TestTransferBot::test_batch_transfer_from_file_success -v

# With coverage
pytest tests/test_bot_transfer.py --cov=bots.bot_transfer --cov=page_objects.transfer_page
```

### Test Categories

- **TransferTask**: 5 tests - Configuration class
- **TransferBot**: 6 tests - Bot functionality
- **TransferPage**: 4 tests - Page interactions
- **Integration**: 1 test - End-to-end workflow

**Total**: 15+ tests with 85%+ coverage

---

## Sample Files

### Sample Input File

See `input/sample_transfer_input.xlsx` for example format:

| RECORD_ID | SOURCE_USER | TARGET_USER | LOCATION |
|-----------|-------------|-------------|----------|
| R1001 | user_101 | user_201 | loc_A |
| R1002 | user_101 | user_201 | loc_A |
| R1003 | user_101 | user_201 | loc_B |
| R1004 | user_102 | user_202 | loc_A |
| R1005 | user_102 | user_202 | loc_B |
| R1006 | user_102 | user_202 | loc_B |

This creates 4 groups:
1. user_101 → user_201 @ loc_A (2 records)
2. user_101 → user_201 @ loc_B (1 record)
3. user_102 → user_202 @ loc_A (1 record)
4. user_102 → user_202 @ loc_B (2 records)

---

## Logging

### Log Levels

- **INFO**: Progress updates, group information
- **DEBUG**: Detailed record processing
- **WARNING**: Skipped records, errors
- **ERROR**: Critical failures

### Log File

`automation.log` contains complete details

### Console Output

With `-v` flag, see real-time progress:
```
Processing Group 1/2
  Source User: user_101
  Target User: user_201
  Records: 5
Processing chunk 1/1 (5 records)
Adding 5 records to transfer
Successfully added 5 records
Setting target user: user_201
Submitting transfer...
Transfer result: SUCCESS
```

---

## Performance

### Typical Performance

- **Small**: <100 records, 2-5 minutes
- **Medium**: 100-500 records, 5-20 minutes
- **Large**: 500+ records, 20+ minutes

### Factors Affecting Speed

- Number of groups (more groups = more page loads)
- Chunk size (larger chunks = fewer submissions)
- Network latency
- Page load times

---

## Best Practices

1. **Group Logically**: Organize transfers by source/target for efficiency
2. **Use Chunks**: Don't transfer 1000s of records in one submission
3. **Verify First**: Test with small batch before large transfer
4. **Monitor Logs**: Check for skipped records
5. **Handle Errors**: Use confirmation mode to pause on errors

---

## Integration with Other Bots

Transfer Bot can work with other bots in sequence:

```bash
# First download documents
python main.py -d -f records.xlsx -o output/

# Then transfer records
python main.py -t -f transfer_list.xlsx -v
```

---

## Support

For issues or questions:

1. Check `TRANSFER_BOT_SUMMARY.md` for detailed implementation notes
2. Review `bots/README.md` for architecture overview
3. See `tests/test_bot_transfer.py` for usage examples
4. Check `automation.log` for detailed error messages

---

**Transfer Bot Status**: ✅ Production Ready

**Test Coverage**: 15+ tests, 85%+ coverage

**Sanitization**: ✅ Complete - No company-specific references

