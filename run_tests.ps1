# Run Tests Script for Ambiguity Detection System (Windows PowerShell)
# This script executes all tests and generates a comprehensive report

$ErrorActionPreference = "Stop"

Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "Running Ambiguity Detection System Tests" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# Check if running in virtual environment
if ([string]::IsNullOrEmpty($env:VIRTUAL_ENV)) {
    Write-Host "Warning: Virtual environment not detected." -ForegroundColor Yellow
    Write-Host "Please activate the virtual environment first:" -ForegroundColor Yellow
    Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor Green
    Write-Host ""
}

# Initialize test results file
$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
"Test Execution Date: $timestamp" | Out-File -FilePath test_results.txt

# Run tests
Write-Host "[1/3] Executing unit tests..." -ForegroundColor Yellow
$testOutput = python -m unittest test_ambiguity_detector -v 2>&1
$TEST_STATUS = $LASTEXITCODE
$testOutput | Tee-Object -FilePath test_results.txt -Append | Write-Host

Write-Host ""
Write-Host "[2/3] Processing sample discussions..." -ForegroundColor Yellow
$processOutput = python process_discussions.py team_discussions.json ambiguity_report.json 2>&1
$PROCESS_STATUS = $LASTEXITCODE
$processOutput | Tee-Object -FilePath test_results.txt -Append | Write-Host

# Generate test summary
Write-Host ""
Write-Host "[3/3] Generating test summary..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1

@"

=====================================================
TEST EXECUTION SUMMARY
=====================================================
Test Execution Date: $timestamp
Python Version: $pythonVersion
Unit Tests Status: $(if ($TEST_STATUS -eq 0) { "PASSED" } else { "FAILED" })
Process Execution Status: $(if ($PROCESS_STATUS -eq 0) { "PASSED" } else { "FAILED" })
=====================================================
"@ | Tee-Object -FilePath test_results.txt -Append | Write-Host

# Print summary
Write-Host ""
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host "TEST RESULTS" -ForegroundColor Cyan
Write-Host "======================================================" -ForegroundColor Cyan

if ($TEST_STATUS -eq 0) {
    Write-Host "✓ All unit tests PASSED" -ForegroundColor Green
} else {
    Write-Host "✗ Some unit tests FAILED" -ForegroundColor Red
}

if ($PROCESS_STATUS -eq 0) {
    Write-Host "✓ Discussion processing PASSED" -ForegroundColor Green
} else {
    Write-Host "✗ Discussion processing FAILED" -ForegroundColor Red
}

Write-Host ""
Write-Host "Full results saved to: test_results.txt" -ForegroundColor Yellow
Write-Host "Ambiguity report saved to: ambiguity_report.json" -ForegroundColor Yellow
Write-Host "======================================================" -ForegroundColor Cyan
Write-Host ""

# Exit with appropriate status
if ($TEST_STATUS -eq 0 -and $PROCESS_STATUS -eq 0) {
    Write-Host "SUCCESS: All tests completed successfully" -ForegroundColor Green
    exit 0
} else {
    Write-Host "FAILURE: Some tests did not pass" -ForegroundColor Red
    exit 1
}
