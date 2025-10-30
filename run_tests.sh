#!/usr/bin/env bash
set -e
# Run Python tests and output summary
pytest -q || true
