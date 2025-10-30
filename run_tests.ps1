# PowerShell script for running tests on Windows
pytest -q
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }