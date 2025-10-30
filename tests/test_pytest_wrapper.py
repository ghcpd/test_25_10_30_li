"""Pytest wrapper to run the existing test runner under pytest.

This file lets pytest discover and execute the repository's test-runner so we can
run pytest and capture results via the test harness.
"""

import importlib.util
import os

# Load the local `test_runner.py` by path to avoid conflicts with any installed
# package named `tests` in site-packages.
spec_path = os.path.join(os.path.dirname(__file__), "test_runner.py")
spec = importlib.util.spec_from_file_location("local_test_runner", spec_path)
test_runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(test_runner)


def test_wrapper_runs_test_runner_and_checks_exit_code():
    rc = test_runner.run_tests()
    assert rc == 0, f"test runner failed with exit code {rc}"
