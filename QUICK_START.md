# Quick Start Guide - Ambiguity Detection System

## 5-Minute Setup

### Windows (PowerShell)
```powershell
.\setup.ps1
.\venv\Scripts\Activate.ps1
python test_ambiguity_detector.py  # Run tests
python process_discussions.py       # Process discussions
```

### Linux/macOS (bash)
```bash
bash setup.sh
source venv/bin/activate
python test_ambiguity_detector.py  # Run tests
python process_discussions.py       # Process discussions
```

## What Gets Detected?

The system flags ambiguous words like:
- **simpler, modern, faster, intuitive, optimize, improve**
- **professional, vibrant, organized, smoother, clearer, relevant**

For each flagged word, it generates a clarification prompt. Example:

```
Sentence: "Make the UI simpler"
Ambiguity Type: subjective_adjective
Clarification: What does 'simpler' mean? Fewer elements, simpler navigation, 
              or fewer colors?
```

## Output Files

After running `python process_discussions.py`:

1. **ambiguity_report.json** - Detailed JSON report with:
   - Statistics (coverage %, ambiguity rate %)
   - Per-discussion findings
   - Specific sentences and clarification prompts

2. **Console Output** - Summary with key metrics

## Example: Using Programmatically

```python
from ambiguity_detector import AmbiguityDetector

detector = AmbiguityDetector()

# Analyze one discussion
discussion = {
    "id": 1,
    "content": "The UI should be simpler and faster"
}
report = detector.analyze_discussion(discussion)
print(report)
```

## Test Results Expected

- Total Tests: 31
- Pass Rate: 100%
- Edge Cases: All handled
- Execution Time: < 3 milliseconds

## Files You Need

Essential:
- `ambiguity_detector.py` - Core detector
- `process_discussions.py` - Main script
- `team_discussions.json` - Input data

For Testing:
- `test_ambiguity_detector.py` - 31 test cases
- `run_tests.sh` / `run_tests.ps1` - Automated runner

For Setup:
- `setup.sh` / `setup.ps1` - Environment setup
- `requirements.txt` - Dependencies (minimal)

## Common Tasks

### Process your own discussions
```bash
python process_discussions.py YOUR_FILE.json output.json
```

### Run specific test
```bash
python -m unittest test_ambiguity_detector.TestAmbiguityDetector.test_simple_string_with_ambiguous_keyword
```

### Check Python version
```bash
python --version  # Should be 3.8+
```

## Supported Input Formats

```json
// Simple string
{"id": 1, "content": "The UI should be simpler."}

// List of strings
{"id": 2, "content": ["Simplify layout.", "Make colors vibrant."]}

// Nested dictionary
{"id": 3, "content": {
  "page1": ["Simplify layout.", "Make colors vibrant."],
  "page2": ["Icons should be intuitive."]
}}

// Complex nesting (fully supported)
{"id": 4, "content": [
  "Start here.",
  {"level1": ["Make it simpler.", {"level2": "Add modern look."}]},
  "End here."
]}
```

## Report JSON Structure

```json
{
  "metadata": {
    "total_discussions": 20,
    "analysis_tool": "ambiguity_detector",
    "version": "1.0"
  },
  "statistics": {
    "total_discussions": 20,
    "total_sentences": 23,
    "total_ambiguous_sentences": 19,
    "discussions_with_ambiguity": 16,
    "coverage": "80.0%",
    "ambiguity_rate": "82.6%"
  },
  "reports": [
    {
      "discussion_id": 1,
      "total_sentences": 1,
      "ambiguous_sentences": 1,
      "findings": [
        {
          "sentence": "The UI should be simpler for users.",
          "ambiguity_type": "subjective_adjective",
          "clarification_prompt": "What does 'simpler' mean?"
        }
      ]
    }
  ]
}
```

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Python not found | Install Python 3.8+ from python.org |
| setup.ps1 fails on Windows | Run PowerShell as Administrator, then: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| Permission denied on setup.sh | Run: `chmod +x setup.sh run_tests.sh` |
| Module not found | Ensure virtual environment is activated and requirements installed |
| Tests failing | Make sure all Python files are in same directory |

## Performance

- Single discussion: < 1 ms
- 20 discussions: < 50 ms
- Full test suite: 3 ms
- Memory: Minimal (< 2MB)

## Documentation

- **README_IMPLEMENTATION.md** - Comprehensive guide
- **EXECUTION_SUMMARY.txt** - Test results & validation
- **This file** - Quick reference

---

**Ready to use! Start with: `bash setup.sh` or `.\setup.ps1`**
