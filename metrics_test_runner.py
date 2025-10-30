import json
from pathlib import Path
from typing import Dict

from ambiguity_detector import analyze_discussions


TEST_FILE = Path(__file__).resolve().parent / "team_discussions.json"


def load_expected() -> Dict[int, int]:
    # define expected ambiguous sentence counts for a subset
    return {
        1: 1,
        4: 3,
        5: 2,
        19: 1,
    }


def run():
    data = json.loads(TEST_FILE.read_text(encoding="utf-8"))
    discussions = data["team_discussions"]
    reports = analyze_discussions(discussions)
    by_id = {r["discussion_id"]: r for r in reports}

    expected = load_expected()
    correct = 0
    for did, exp_count in expected.items():
        got = by_id.get(did, {}).get("ambiguous_sentences")
        if got == exp_count:
            correct += 1

    accuracy = correct / len(expected) if expected else 0.0
    coverage = len(expected) / len(discussions) if discussions else 0.0

    # Edge-case tests
    edge_cases = [
        {"id": 1000, "content": [None, True, 123, {"a": []}]},
        {"id": 1001, "content": ""},
    ]
    edge_success = 0
    for e in edge_cases:
        r = analyze_discussions([e])[0]
        # success if no sentences extracted
        if r["total_sentences"] == 0:
            edge_success += 1

    edge_rate = edge_success / len(edge_cases)

    summary = {
        "accuracy": accuracy,
        "coverage": coverage,
        "edge_case_success_rate": edge_rate,
        "details": {"expected_checked": len(expected), "total_discussions": len(discussions)},
    }

    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    run()
