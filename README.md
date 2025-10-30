```markdown
# test_25_10_30_li

This project contains a tool to detect ambiguous design language in team discussions.

Usage
-----

1. Create environment and install dependencies (Unix):
   ./setup.sh

2. Run tests (Unix):
   ./run_tests.sh

   Or on Windows PowerShell:
   ./run_tests.ps1

Files
-----
- `src/ambiguity_detector.py`: core implementation that recursively parses discussion content and detects ambiguous sentences.
- `scripts/generate_report.py`: small utility to create a JSON report from the dataset and save it to `reports/`.
- `tests/test_ambiguity_detector.py`: unit tests and dataset-based checks.
- `team_discussions.json`: sample dataset used by tests.
- `requirements.txt`, `setup.sh`, `run_tests.sh` & `run_tests.ps1`: reproducible test environment.

