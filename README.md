# Ambiguity Detector

This repository contains a small Python tool to detect ambiguous design feedback in team discussions.

Files added:

- `ambiguity_detector.py`: main implementation. Use: `python ambiguity_detector.py team_discussions.json report.json`
- `tests/test_ambiguity_detector.py`: pytest tests that validate behavior on the provided `team_discussions.json`.
- `requirements.txt`: pin minimal test dependency (`pytest`).
- `setup.sh`: helper to create a virtualenv and install deps (POSIX).
- `run_tests.sh` / `run_tests.ps1`: scripts to run tests on POSIX and Windows respectively.

Environment (reproducible):

1. Create and activate a virtual environment (or use your existing Python environment). On Windows PowerShell:

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Note: On Windows, if the `python` command is not available the PowerShell runner will try the `py -3` launcher (installed by the official Python for Windows installer). If neither is available, install Python and ensure `python` or `py` is on PATH.

2. Run tests:

Windows PowerShell:

```powershell
.\run_tests.ps1
```

POSIX / Git Bash:

```bash
./run_tests.sh
```

Design notes:
- The detector uses a keyword map to detect ambiguous words and emits a clarification prompt template per keyword.
- The extractor recursively visits nested lists and dictionaries and splits string content into sentences.
# test_25_10_30_li