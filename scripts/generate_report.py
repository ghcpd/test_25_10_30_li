import json
import os
from src.ambiguity_detector import analyze_discussions, save_report

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "team_discussions.json")
OUT = os.path.join(ROOT, "reports", "ambiguity_report.json")

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    reports = analyze_discussions(data.get("team_discussions", []))
    save_report(reports, OUT)
    print("Saved report to", OUT)
