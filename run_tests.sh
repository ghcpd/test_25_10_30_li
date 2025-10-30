#!/usr/bin/env bash
set -euo pipefail
python metrics_test_runner.py
# disable pytest plugin autoload to avoid loading external pytest plugins from global/site packages
export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
python -m pytest -q
