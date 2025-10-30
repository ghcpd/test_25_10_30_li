# PowerShell script to run tests
.\.venv\Scripts\Activate; pytest -q --maxfail=1; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE } else { Write-Host "Tests completed" }