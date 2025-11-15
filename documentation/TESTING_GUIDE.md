# Testing Guide - Quick Reference

## 🎯 Quick Commands

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Category
```bash
pytest tests/test_data_validation.py -v      # Data validation
pytest tests/test_success_scenarios.py -v    # Success scenarios
pytest tests/test_failure_scenarios.py -v    # Failure scenarios
pytest tests/test_infrastructure.py -v       # Infrastructure
```

### Generate Coverage Report
```bash
pytest tests/ --cov=. --cov-report=html
open htmlcov/index.html  # View report
```

### Using Test Runner Script
```bash
./run_tests.sh all          # All tests
./run_tests.sh data         # Data validation only
./run_tests.sh success      # Success scenarios only
./run_tests.sh failure      # Failure scenarios only
./run_tests.sh infra        # Infrastructure only
./run_tests.sh coverage     # With coverage report
./run_tests.sh quick        # Essential tests only
```

---

## 📊 Test Suite Overview

| Category | Tests | Purpose |
|----------|-------|---------|
| **Data Validation** | 12 | Input parsing, validation, quality checks |
| **Success Scenarios** | 18 | Happy path execution, integrations |
| **Failure Scenarios** | 20 | Error handling, edge cases, recovery |
| **Infrastructure** | 30 | System setup, configuration, resources |
| **TOTAL** | **80+** | **Comprehensive coverage** |

---

## 🔍 What Each Test Category Covers

### Data Validation Tests
✅ Valid Excel parsing  
✅ Minimal Excel (RECORD_ID only)  
✅ Invalid/missing data  
✅ Small file detection  
✅ Record ID extraction  
✅ URL validation  
✅ Large datasets (100+ records)  

### Success Scenario Tests
✅ Document downloads  
✅ Batch processing  
✅ URL capture  
✅ Statistics calculation  
✅ Page object interactions  
✅ File operations  
✅ CSV exports  

### Failure Scenario Tests
✅ Timeouts (page load, file ops)  
✅ Navigation errors  
✅ Element not found  
✅ Invalid directories  
✅ Corrupted files  
✅ Browser crashes  
✅ Error recovery  

### Infrastructure Tests
✅ Browser initialization  
✅ Logging setup  
✅ Configuration loading  
✅ Resource cleanup  
✅ Environment setup  
✅ Cross-platform compatibility  

---

## 📖 Detailed Documentation

For comprehensive testing documentation, see:

- **`tests/README.md`** - Complete test guide with examples
- **`tests/TEST_SUMMARY.md`** - Executive summary and statistics
- **`ARCHITECTURE.md`** - Testing architecture details

---

## 🚀 Getting Started

### 1. Install Test Dependencies
```bash
pip install pytest pytest-cov pytest-mock
```

### 2. Run Quick Validation
```bash
./run_tests.sh quick -q
```

### 3. Run Full Suite
```bash
pytest tests/ -v
```

### 4. Check Coverage
```bash
./run_tests.sh coverage
```

---

## 💡 Tips

- **Quick feedback**: Use `./run_tests.sh quick` for fast validation
- **Verbose output**: Add `-v` or `-vv` for more details
- **Stop on first failure**: Add `-x` flag to pytest
- **Run specific test**: `pytest tests/test_file.py::TestClass::test_method`
- **Watch mode**: Use `pytest-watch` for continuous testing

---

**Expected Result**: All tests pass with 85%+ code coverage ✅

