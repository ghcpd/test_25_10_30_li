#!/usr/bin/env bash
set -e
# Install requirements (optional) then run the test runner.
python -m pip install -r requirements.txt
python -u tests/test_runner.py
