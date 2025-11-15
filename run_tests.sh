#!/bin/bash

# Test Runner Script
# Convenient script to run different test suites

set -e  # Exit on error

echo "=========================================="
echo "Web Document Automation Framework - Tests"
echo "=========================================="
echo ""

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "❌ pytest not found. Installing test dependencies..."
    pip install pytest pytest-cov pytest-mock
    echo "✅ Test dependencies installed"
    echo ""
fi

# Parse command line arguments
TEST_TYPE=${1:-all}
VERBOSE=${2:--v}

case $TEST_TYPE in
    all)
        echo "Running ALL tests..."
        pytest tests/ $VERBOSE
        ;;
    
    data)
        echo "Running DATA VALIDATION tests..."
        pytest tests/test_data_validation.py $VERBOSE
        ;;
    
    success)
        echo "Running SUCCESS SCENARIO tests..."
        pytest tests/test_success_scenarios.py $VERBOSE
        ;;
    
    failure)
        echo "Running FAILURE SCENARIO tests..."
        pytest tests/test_failure_scenarios.py $VERBOSE
        ;;
    
    infra)
        echo "Running INFRASTRUCTURE tests..."
        pytest tests/test_infrastructure.py $VERBOSE
        ;;
    
    coverage)
        echo "Running tests with COVERAGE report..."
        pytest tests/ --cov=. --cov-report=html --cov-report=term $VERBOSE
        echo ""
        echo "📊 Coverage report generated: htmlcov/index.html"
        ;;
    
    quick)
        echo "Running QUICK test suite (essential tests only)..."
        pytest tests/test_data_validation.py::TestDataValidation::test_parse_valid_excel_file \
               tests/test_success_scenarios.py::TestSuccessfulProcessing::test_successful_batch_processing \
               tests/test_infrastructure.py::TestBrowserSetup::test_webdriver_initialization \
               $VERBOSE
        ;;
    
    *)
        echo "Usage: $0 [test_type] [verbosity]"
        echo ""
        echo "Test Types:"
        echo "  all       - Run all tests (default)"
        echo "  data      - Data validation tests"
        echo "  success   - Success scenario tests"
        echo "  failure   - Failure scenario tests"
        echo "  infra     - Infrastructure tests"
        echo "  coverage  - Run with coverage report"
        echo "  quick     - Run essential tests only"
        echo ""
        echo "Verbosity:"
        echo "  -v        - Verbose (default)"
        echo "  -vv       - Extra verbose"
        echo "  -q        - Quiet (only failures)"
        echo ""
        echo "Examples:"
        echo "  $0 all -v           # All tests, verbose"
        echo "  $0 data -vv         # Data tests, extra verbose"
        echo "  $0 coverage         # Generate coverage report"
        echo "  $0 quick -q         # Quick test suite, quiet"
        exit 1
        ;;
esac

echo ""
echo "✅ Tests completed!"

