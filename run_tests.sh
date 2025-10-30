#!/bin/bash

# Run Tests Script for Ambiguity Detection System
# This script executes all tests and generates a comprehensive report

set -e

echo "======================================================"
echo "Running Ambiguity Detection System Tests"
echo "======================================================"
echo ""

# Check if running in virtual environment
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "Warning: Virtual environment not detected."
    echo "Please activate the virtual environment first:"
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
        echo "  source venv/Scripts/activate"
    else
        echo "  source venv/bin/activate"
    fi
    echo ""
fi

# Run tests
echo "[1/3] Executing unit tests..."
python -m unittest test_ambiguity_detector -v 2>&1 | tee test_results.txt
TEST_STATUS=${PIPESTATUS[0]}

echo ""
echo "[2/3] Processing sample discussions..."
python process_discussions.py team_discussions.json ambiguity_report.json 2>&1 | tee -a test_results.txt
PROCESS_STATUS=$?

echo ""
echo "[3/3] Generating test summary..."
echo "" >> test_results.txt
echo "=====================================================" >> test_results.txt
echo "TEST EXECUTION SUMMARY" >> test_results.txt
echo "=====================================================" >> test_results.txt
echo "Test Execution Date: $(date)" >> test_results.txt
echo "Python Version: $(python --version)" >> test_results.txt
echo "Unit Tests Status: $([ $TEST_STATUS -eq 0 ] && echo 'PASSED' || echo 'FAILED')" >> test_results.txt
echo "Process Execution Status: $([ $PROCESS_STATUS -eq 0 ] && echo 'PASSED' || echo 'FAILED')" >> test_results.txt
echo "=====================================================" >> test_results.txt

# Print summary
echo ""
echo "======================================================"
echo "TEST RESULTS"
echo "======================================================"
if [ $TEST_STATUS -eq 0 ]; then
    echo "✓ All unit tests PASSED"
else
    echo "✗ Some unit tests FAILED"
fi

if [ $PROCESS_STATUS -eq 0 ]; then
    echo "✓ Discussion processing PASSED"
else
    echo "✗ Discussion processing FAILED"
fi

echo ""
echo "Full results saved to: test_results.txt"
echo "Ambiguity report saved to: ambiguity_report.json"
echo "======================================================"
echo ""

# Exit with appropriate status
if [ $TEST_STATUS -eq 0 ] && [ $PROCESS_STATUS -eq 0 ]; then
    echo "SUCCESS: All tests completed successfully"
    exit 0
else
    echo "FAILURE: Some tests did not pass"
    exit 1
fi
