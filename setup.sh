#!/usr/bin/env bash
# Setup script - creates a virtual environment and installs requirements
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Setup complete. Activate with: source .venv/bin/activate"