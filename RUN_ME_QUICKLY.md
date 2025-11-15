# 🚀 Run Me Quickly

**Quick command reference to run bots and tests immediately.**

---

## 📋 Prerequisites

```bash
# Install dependencies (one-time setup)
pip install -r requirements.txt
```

---

## 🤖 Run Bots

### Document Processor Bot

```bash
python main.py -d -f input/sample_input_document_processor.xlsx -o output/ -v
```

### Transfer Bot

```bash
python main.py -t -f input/sample_input_transfer_bot.xlsx -v
```

---

## 🧪 Run Tests

### Document Processor Tests

```bash
pytest tests/test_data_validation.py tests/test_success_scenarios.py tests/test_failure_scenarios.py tests/test_infrastructure.py -v
```

### Transfer Bot Tests

```bash
pytest tests/test_bot_transfer.py -v
```

### All Tests

```bash
pytest tests/ -v
```

### Tests with Coverage

```bash
pytest tests/ --cov=bots --cov=page_objects --cov-report=html
```

---

## 📊 Quick Test Commands

```bash
# Quick smoke test (fastest)
./run_tests.sh quick

# All tests
./run_tests.sh all

# With coverage report
./run_tests.sh coverage
```

---

## ✅ That's It!

**For detailed documentation, see:**
- Main README: [`README.md`](README.md)
- Quick Start: [`documentation/QUICKSTART.md`](documentation/QUICKSTART.md)
- Document Processor: [`bots/DOCUMENT_PROCESSOR_README.md`](bots/DOCUMENT_PROCESSOR_README.md)
- Transfer Bot: [`bots/TRANSFER_BOT_README.md`](bots/TRANSFER_BOT_README.md)

