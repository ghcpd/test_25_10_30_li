# test_25_10_30_li

## Ambiguity Detector Usage
The repository includes a small tool to detect ambiguous statements in team discussion data.

### Setup
Windows (PowerShell):

1. Run `.\setup.ps1` (or manually: `python -m venv .venv; .\.venv\Scripts\Activate; python -m pip install -r requirements.txt`).
2. Activate the environment: `.\.venv\Scripts\Activate`.

Linux/macOS (bash):

1. Run `./setup.sh`.
2. Activate: `source .venv/bin/activate`.

### Run the detector

```
python -m ambiguous_detector.detector team_discussions.json reports/output.json
```

### Run tests

PowerShell:

```
.\.venv\Scripts\Activate
./run_tests.ps1
```

bash:

```
source .venv/bin/activate
./run_tests.sh
```


## Files of Interest
- `ambiguous_detector/detector.py` — Core detection logic and CLI.
- `tests/` — Test suite and evaluation scripts.
- `run_tests.*`, `setup.*`, `requirements.txt` — Test and environment scripts