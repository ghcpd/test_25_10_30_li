#!/usr/bin/env bash
# Run pytest and summarize
. .venv/bin/activate
pytest -q --maxfail=1 || exit 1
echo "Tests completed"