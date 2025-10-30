#!/usr/bin/env bash
# Setup script to create a virtual environment and install the pinned requirements.
# Usage: ./setup.sh

set -e
python -m venv .venv
# Activate the venv in this script (POSIX shells)
if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  . .venv/bin/activate
fi
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo "Virtual environment created in .venv. Activate it with:\n  source .venv/bin/activate (macOS / Linux)\n  .\.venv\Scripts\Activate.ps1 (PowerShell on Windows)\nThen run: ./run_tests.sh or python tests/test_runner.py"
