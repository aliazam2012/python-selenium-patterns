# Document Processor Bot - Quick Reference

## Overview

The Document Processor Bot automates batch document processing and downloads. It reads document instructions from Excel files, processes records with intelligent retry logic, validates quality, and generates comprehensive reports.

---

## Quick Start

### 1. Prepare Input File

Create an Excel file with these columns:

```
RECORD_ID    | ORDER   | TREATMENT (optional)
-------------|---------|--------------------
R1001        | O1001   | T1001
R1002        | O1002   | T1002
R1003        | O1003   | T1003
```

### 2. Run Processing

```bash
python main.py -d -f your_input_file.xlsx -o output/ -v
```

---

## Command Line Options

```bash
python main.py -d [options]

Required:
  -d, --download       Enable document processing mode
  -f, --file FILE      Input Excel file
  -o, --output DIR     Output directory for downloads

Optional:
  -v, --verbose        Enable verbose logging
  -e, --env ENV        Environment (production/staging/qa/dev)
  -m, --mode MODE      Task mode: download or open (default: download)
  -l, --language LANG  Language preference (default/english)
  --headless           Run browser in headless mode
```

---

## Input File Format

### Required Columns
- **RECORD_ID**: Identifier for documents to process

### Optional Columns (for reference)
- **ORDER**: Order number for tracking
- **TREATMENT**: Treatment identifier

### Flexible Column Names

You can customize column names - the processor is flexible with column detection.

---

## How It Works

### 1. Input Parsing
- Reads Excel file with flexible schema
- Validates required columns
- Handles various column names

### 2. Two-Phase Processing

**Phase 1: Initial Processing**
- Process all records from input file
- Download/open documents as specified
- Track successes and failures

**Phase 2: Retry Phase**
- Automatically reprocess failed records
- Multiple retry attempts with backoff
- Smart error recovery

### 3. Quality Validation
- Checks downloaded file sizes
- Validates file completeness
- Flags suspicious downloads for review

### 4. Reporting
- Real-time progress updates (30-minute checkpoints)
- Final statistics and summary
- CSV export of processed records with URLs
- Detailed logging

---

## Examples

### Example 1: Basic Document Download

```bash
python main.py -d -f input/documents.xlsx -o output/ -v
```

**Output**:
```
Starting document processing...
Loaded 10 records from file

Phase 1: Initial Processing
Processing record 1/10: R1001
Document downloaded: R1001_document.pdf
...
Phase 1 complete: 8 succeeded, 2 failed

Phase 2: Retry Failed Records
Retrying record R1005...
Retry succeeded: R1005
...
Phase 2 complete: 1 succeeded, 1 still failed

Final Statistics:
Total records: 10
Successfully processed: 9
Failed: 1
Success rate: 90%
```

### Example 2: Headless Mode

```bash
python main.py -d -f documents.xlsx -o output/ --headless
```

Runs without visible browser window (useful for servers/automation).

### Example 3: Different Environment

```bash
python main.py -d -f documents.xlsx -o output/ -e staging -v
```

Processes against staging environment instead of production.

### Example 4: Open Mode (No Download)

```bash
python main.py -d -f documents.xlsx -o output/ -m open
```

Opens documents in browser tabs without downloading.

---

## Programmatic Usage

### Basic Processing

```python
from bots.bot_document_processor import DocumentProcessor

# Initialize processor
processor = DocumentProcessor(environment='production', headless=False)

# Run batch processing
processor.process_documents_batch(confirmation=True)

# Cleanup
processor.cleanup()
```

### With Custom Configuration

```python
from bots.bot_document_processor import DocumentProcessor
from config import config

# Configure
config['file'] = 'my_documents.xlsx'
config['output'] = 'my_output/'
config['task_mode'] = 'download'
config['environment'] = 'staging'

# Process
processor = DocumentProcessor(environment='staging')
processor.process_documents_batch(confirmation=True)
```

---

## Configuration

### Batch Settings

Modify in `config.py`:

```python
constants = {
    'batch_processing_chunk_size': 50,  # Records per batch
    'pause_interval_between_items': 2,   # Seconds between items
}
```

### Timeouts

```python
constants = {
    'timeouts': {
        'FAST': 5,
        'NORMAL': 10,
        'SLOW': 30,
        'VERY_SLOW': 60
    }
}
```

### Retry Configuration

```python
constants = {
    'max_retry_attempts': 3,
    'retry_delay_seconds': 5
}
```

---

## Features

### 1. Intelligent Retry Logic
- Automatic retry of failed records
- Exponential backoff
- Configurable retry attempts
- Smart error recovery

### 2. Progress Tracking
- Real-time progress updates
- 30-minute checkpoint reporting
- ETA calculation
- Statistics tracking

### 3. Quality Validation
- File size checking
- Completeness validation
- Suspicious file detection
- Automatic flagging for review

### 4. Comprehensive Reporting
- Success/failure counts
- Processing time
- Error details
- CSV export with URLs

### 5. Multi-Environment Support
- Production, staging, qa, dev
- Environment-specific configuration
- Easy environment switching

---

## Troubleshooting

### Documents Not Found

**Problem**: Some documents skipped or not found

**Solutions**:
- Verify RECORD_ID values are correct
- Check records exist in target system
- Review log file for specific errors
- Ensure proper permissions

### Download Fails

**Problem**: Downloads fail or incomplete

**Solutions**:
- Check network connectivity
- Verify output directory permissions
- Try with verbose mode (-v) for details
- Check disk space

### Slow Processing

**Problem**: Processing takes too long

**Solutions**:
- Reduce batch size in config
- Use headless mode (--headless)
- Check network latency
- Process in smaller batches

### Small/Incomplete Files

**Problem**: Downloaded files are too small

**Solutions**:
- Files are automatically flagged
- Check "problematic_records.txt" in output
- Review and reprocess flagged records
- May need manual intervention

---

## Output Files

### Downloaded Documents

Location: `<output_directory>/`

Format: Original filename or generated name

### Logs

**Console Output**: Real-time progress and errors

**Log File**: `automation.log` - Complete details

### Reports

**CSV Export**: `processed_documents.csv`
- Record IDs
- Document URLs
- Processing status
- Timestamps

**Problematic Records**: `problematic_records.txt`
- Records with small/incomplete files
- Requires manual review

---

## Performance

### Typical Performance

- **Small**: <50 records, 5-15 minutes
- **Medium**: 50-200 records, 15-45 minutes  
- **Large**: 200-500 records, 45-120 minutes
- **Very Large**: 500+ records, 2+ hours

### Factors Affecting Speed

- Network latency
- Document size
- Number of failed records requiring retry
- Pause intervals between items
- Environment (headless is faster)

---

## Best Practices

1. **Test First**: Run with small batch (5-10 records) first
2. **Use Verbose**: Always use `-v` for detailed logging
3. **Monitor Progress**: Watch 30-minute checkpoint updates
4. **Review Failures**: Check problematic records list
5. **Staged Processing**: Process in batches of 200-500 for large datasets
6. **Backup Input**: Keep original input file safe
7. **Check Output**: Verify downloaded files after processing

---

## Integration with Other Bots

Document Processor can work with other bots in sequence:

```bash
# First process documents
python main.py -d -f documents.xlsx -o output/ -v

# Then transfer related records
python main.py -t -f transfer_list.xlsx -v
```

---

## Logging

### Log Levels

- **INFO**: Progress updates, statistics
- **DEBUG**: Detailed record processing (with -v)
- **WARNING**: Retries, quality issues
- **ERROR**: Critical failures

### Log File

`automation.log` contains complete processing details:
- All records processed
- Success/failure status
- Error messages
- Timing information

### Console Output

With `-v` flag, see real-time progress:
```
Processing record 15/100: R1015
Document found: example.pdf
Download successful
Progress: 15% complete (ETA: 25 minutes)
```

---

## Sample Files

### Sample Input File

See `input/sample_input_document_processor.xlsx` for example format:

| RECORD_ID | ORDER | TREATMENT |
|-----------|-------|-----------|
| R1001 | O1001 | T1001 |
| R1002 | O1002 | T1002 |
| R1003 | O1003 | T1003 |

**Contains**: 6 sample records demonstrating document processing

---

## Related Documentation

- **Main README**: [../README.md](../README.md)
- **Bot Architecture**: [README.md](README.md)
- **Full Documentation**: [../documentation/DOCUMENT_PROCESSOR.md](../documentation/DOCUMENT_PROCESSOR.md)
- **Quick Start**: [../documentation/QUICKSTART.md](../documentation/QUICKSTART.md)
- **Testing Guide**: [../documentation/TESTING_GUIDE.md](../documentation/TESTING_GUIDE.md)

---

**Document Processor Status**: ✅ Production Ready

**Test Coverage**: 80+ tests, 85%+ coverage

**Sanitization**: ✅ Complete - No company-specific references

