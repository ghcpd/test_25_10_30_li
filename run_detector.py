"""Small wrapper to call `ambiguity_detector` with clearer defaults.

Example:
  python run_detector.py team_discussions.json

It writes `team_discussions_ambiguity_reports.json` by default.
"""

import sys
from ambiguity_detector import analyze_file

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_detector.py <input_json> [output_json]")
        sys.exit(2)
    inp = sys.argv[1]
    out = None
    if len(sys.argv) >= 3:
        out = sys.argv[2]
    analyze_file(inp, out or None)  # analyze_file will choose default output name if out is None
