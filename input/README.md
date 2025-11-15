# Input Directory

This directory contains sample input files for the automation framework.

---

## 📊 Sample Files

### 1. `sample_input_document_processor.xlsx`

**Purpose**: Example input file for the Document Processor bot

**Used by**: `bot_document_processor.py`

**Format**:
```
RECORD_ID | ORDER   | TREATMENT
----------|---------|----------
R1001     | O1001   | T1001
R1002     | O1002   | T1002
...
```

**Usage**:
```bash
python main.py -d -f input/sample_input_document_processor.xlsx -o output/ -v
```

**Contains**: 6 sample records demonstrating batch document processing

---

### 2. `sample_input_transfer_bot.xlsx`

**Purpose**: Example input file for the Transfer bot

**Used by**: `bot_transfer.py`

**Format**:
```
RECORD_ID | SOURCE_USER | TARGET_USER | LOCATION
----------|-------------|-------------|----------
R1001     | user_101    | user_201    | loc_A
R1002     | user_101    | user_201    | loc_A
R1003     | user_102    | user_202    | loc_B
...
```

**Usage**:
```bash
python main.py -t -f input/sample_input_transfer_bot.xlsx -v
```

**Contains**: 6 sample records demonstrating batch transfer with grouping

---

## 📝 Creating Your Own Input Files

### General Guidelines

1. **Excel Format**: Use `.xlsx` format (not `.xls`)
2. **Headers**: First row must contain column names
3. **Data Types**: All data stored as text/string
4. **Empty Cells**: Leave blank, don't use "N/A" or null

### Column Requirements

#### For Document Processing
- **RECORD_ID**: Required - Unique identifier
- **ORDER**: Optional - Order number
- **TREATMENT**: Optional - Treatment identifier

#### For Transfer Operations
- **RECORD_ID**: Required - Record to transfer
- **SOURCE_USER**: Optional - Source user ID (for grouping)
- **TARGET_USER**: Required - Destination user ID
- **LOCATION**: Optional - Location identifier

### Custom Column Names

You can customize column names in your code:

**Document Processing**:
```python
# In bot_document_processor.py or via CLI
processor = DocumentProcessor()
# Column names are flexible
```

**Transfer**:
```python
# In bot_transfer.py
task = TransferTask()
task.record_id_header = 'YOUR_ID_COLUMN'
task.source_user_header = 'YOUR_SOURCE_COLUMN'
task.target_user_header = 'YOUR_TARGET_COLUMN'
task.location_header = 'YOUR_LOCATION_COLUMN'
```

---

## 🎯 Input File Best Practices

### Data Quality

1. **Unique IDs**: Ensure RECORD_ID values are unique
2. **Valid References**: IDs should exist in the target system
3. **Consistent Format**: Use consistent formatting (e.g., all uppercase)
4. **No Special Characters**: Avoid special characters that might cause issues

### File Organization

1. **Descriptive Names**: Use meaningful file names
   - Good: `prod_transfers_2024-11.xlsx`
   - Bad: `data.xlsx`

2. **Backup Originals**: Keep a copy of original files
3. **Version Control**: Use date stamps or version numbers
4. **Separate Environments**: Different files for prod/staging/qa

### Performance Tips

1. **Batch Size**: 50-500 records per file works well
2. **Large Datasets**: Split into multiple files if >1000 records
3. **Grouping**: Group related records together for efficiency
4. **Clean Data**: Remove test/invalid records before running

---

## 📋 Example: Creating a Transfer File

### Step 1: Prepare Data

Create an Excel file with these columns:

| Column | Purpose | Example |
|--------|---------|---------|
| RECORD_ID | Record identifier | R1001 |
| SOURCE_USER | Current owner | user_101 |
| TARGET_USER | New owner | user_201 |
| LOCATION | Site/location | loc_A |

### Step 2: Add Records

```
RECORD_ID | SOURCE_USER | TARGET_USER | LOCATION
----------|-------------|-------------|----------
R1001     | user_101    | user_201    | loc_A
R1002     | user_101    | user_201    | loc_A
R1003     | user_101    | user_201    | loc_B
```

### Step 3: Save and Use

```bash
# Save as: my_transfers.xlsx
# Place in: input/ directory
# Run with:
python main.py -t -f input/my_transfers.xlsx -v
```

---

## 🔍 Validating Input Files

### Before Running Automation

1. **Check Format**
   - File extension is `.xlsx`
   - First row contains headers
   - No blank rows at top

2. **Verify Data**
   - Required columns present
   - No completely empty rows
   - Data types are correct

3. **Test with Small Sample**
   - Run with 5-10 records first
   - Verify results before processing full file

### Validation Checklist

- [ ] File is `.xlsx` format
- [ ] Headers match expected column names
- [ ] RECORD_ID column exists and has unique values
- [ ] Required columns for the bot are present
- [ ] No empty header cells
- [ ] Data starts on row 2 (row 1 is headers)
- [ ] No merged cells
- [ ] No hidden rows/columns with data

---

## 🛠️ Troubleshooting

### Common Issues

**Issue**: "File not found"
- **Solution**: Check file path, ensure file is in `input/` directory

**Issue**: "Column not found"
- **Solution**: Verify column names match exactly (case-sensitive)

**Issue**: "Invalid data format"
- **Solution**: Save as `.xlsx`, not `.xls` or `.csv`

**Issue**: "Empty dataset"
- **Solution**: Ensure data starts on row 2, headers on row 1

**Issue**: "Duplicate IDs"
- **Solution**: Make sure RECORD_ID values are unique

---

## 📦 Sample File Details

### sample_input_document_processor.xlsx

```
Size: ~8.5 KB
Records: 6
Columns: 3 (RECORD_ID, ORDER, TREATMENT)
Purpose: Document processing demo
Last Updated: Nov 14, 2024
```

### sample_input_transfer_bot.xlsx

```
Size: ~5 KB
Records: 6 (creates 4 transfer groups)
Columns: 4 (RECORD_ID, SOURCE_USER, TARGET_USER, LOCATION)
Purpose: Transfer automation demo
Grouping: 2 source users × 2 target users × 2 locations = 4 groups
Last Updated: Nov 14, 2024
```

---

## 🔐 Security Notes

### Sensitive Data

⚠️ **Do not store production data in this directory**

- Sample files are for demonstration only
- Use sanitized/anonymized data for testing
- Keep production data files outside the repository
- Add actual data files to `.gitignore` if needed

### Best Practices

1. **Sanitize Data**: Remove sensitive information before testing
2. **Use Test Accounts**: Use test/demo user IDs
3. **Git Ignore**: Add pattern for your data files to `.gitignore`
4. **Secure Storage**: Store production files in secure locations

---

## 📚 Related Documentation

- **Main README**: [../README.md](../README.md)
- **Document Bot**: [../bots/README.md](../bots/README.md#1-documentprocessor-bot_document_processorpy)
- **Transfer Bot**: [../bots/TRANSFER_BOT_README.md](../bots/TRANSFER_BOT_README.md)
- **Quickstart Guide**: [../documentation/QUICKSTART.md](../documentation/QUICKSTART.md)

---

**Need help?** Check the [troubleshooting section](../README.md#troubleshooting) in the main README.

