Param()
# Try python, otherwise fall back to the py launcher (py -3) which is common on Windows
if (Get-Command python -ErrorAction SilentlyContinue) {
	python metrics_test_runner.py
	python -m pytest -q
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
	py -3 metrics_test_runner.py
	# disable pytest plugin autoload to avoid loading external pytest plugins from global/site packages
	$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = "1"
	py -3 -m pytest -q
} else {
	Write-Error "No Python interpreter found. Install Python or ensure 'python' or 'py' is on PATH."
	exit 1
}
