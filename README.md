# test_25_10_30_li

## Ambiguity detector for team discussions ✅

This repository contains a small Python tool that scans design discussion notes and flags potentially ambiguous or subjective statements using a keyword-based approach. For each discussed item it generates clarification prompts to help teams specify intent.

### Files added

- `ambiguity_detector.py` — core implementation with a CLI.
- `run_detector.py` — small wrapper to call the detector.
- `tests/test_runner.py` — test suite and evaluation metrics.
- `requirements.txt` — test dependencies.
- `setup.sh` — environment setup helper.
- `run_tests.sh`, `run_tests.ps1` — convenience scripts to run the tests.

### Quickstart (macOS / Linux)

1. Create a virtual environment and install deps:

```bash
./setup.sh
```

2. Run the test suite:

```bash
./run_tests.sh
```

### Quickstart (Windows / PowerShell)

1. Create a venv and install dependencies (PowerShell):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -r requirements.txt
```

2. Run the tests:

```powershell
.\run_tests.ps1
```

### Running the detector on the provided dataset

```bash
python run_detector.py team_discussions.json
# writes: team_discussions_ambiguity_reports.json
```

The output JSON contains per-discussion reports with `discussion_id`, `total_sentences`, `ambiguous_sentences`, and `findings` (each finding includes `sentence`, `ambiguity_type`, and `clarification_prompt`).