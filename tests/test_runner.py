"""Test runner for the ambiguity detector.

This script runs a set of test cases, compares the detector output to expected results,
prints per-test pass/fail, and computes evaluation metrics (accuracy, coverage, edge-case success rate).

Run:
  python tests/test_runner.py

The runner returns exit code 0 if all tests pass, non-zero otherwise.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Dict, List, Set, Tuple

# Ensure repo root is importable
REPO_ROOT = os.path.dirname(os.path.dirname(__file__))
sys.path.insert(0, REPO_ROOT)

from ambiguity_detector import analyze_discussions


def load_json(path: str):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def flatten_expected_for_dataset(data) -> Set[Tuple[int, str]]:
    """Return set of (discussion_id, sentence) expected to be ambiguous for the provided dataset.

    This helper is specific to the provided `team_discussions.json` and the keyword list used by the detector.
    """
    expected = set()
    # Manually encode expected ambiguous sentences from the provided dataset.
    # This mirrors the provided test fixture `team_discussions.json` in repository root.
    EXPECTED = {
        1: ["The UI should be simpler for users."],
        2: ["Add a modern look to the dashboard."],
        3: ["Improve backend performance before release."],
        4: ["Simplify layout.", "Make colors more vibrant.", "Icons should be more intuitive."],
        5: ["Make the homepage more intuitive.", "The login process should be faster."],
        6: [],
        7: ["The app should look more professional."],
        8: ["Make the onboarding flow smoother."],
        9: ["Add more vibrant colors to the charts."],
        10: ["Improve error messages for users."],
        11: ["The settings page should be more organized."],
        12: ["Enhance dashboard analytics readability."],
        13: ["The navigation menu should be more intuitive."],
        14: ["Make search results more relevant."],
        15: [],
        16: ["Improve mobile responsiveness."],
        17: ["Make charts easier to interpret."],
        18: ["The feedback form should be simpler and faster."],
        19: ["Optimize the loading speed of the dashboard."],
        20: ["Icons should be clearer and easier to understand."]
    }
    for did, sentences in EXPECTED.items():
        for s in sentences:
            expected.add((did, s))
    return expected


def evaluate_case(reports: List[Dict], expected_set: Set[Tuple[int, str]]) -> Dict:
    predicted_set = set()
    total_sentences = 0
    for r in reports:
        did = r["discussion_id"]
        total_sentences += r.get("total_sentences", 0)
        for f in r.get("findings", []):
            predicted_set.add((did, f.get("sentence")))

    tp = len(predicted_set & expected_set)
    fp = len(predicted_set - expected_set)
    fn = len(expected_set - predicted_set)

    accuracy = tp / (tp + fp + fn) if (tp + fp + fn) > 0 else 1.0
    precision = tp / (tp + fp) if (tp + fp) > 0 else 1.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    coverage = total_sentences  # we'll report count; coverage percentage computed by caller if desired

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "total_sentences": total_sentences,
        "predicted": len(predicted_set),
        "expected": len(expected_set)
    }


def run_tests() -> int:
    repo_root = REPO_ROOT
    data_path = os.path.join(repo_root, "team_discussions.json")
    print("Running ambiguity detector on provided dataset:")
    data = load_json(data_path)
    reports, warnings = analyze_discussions(data)

    expected_set = flatten_expected_for_dataset(data)
    results = evaluate_case(reports, expected_set)

    all_ok = True

    print("\nTest case: provided dataset")
    print(f"  Total sentences extracted: {results['total_sentences']}")
    print(f"  Expected ambiguous sentences: {results['expected']}")
    print(f"  Predicted ambiguous sentences: {results['predicted']}")
    print(f"  TP={results['tp']}, FP={results['fp']}, FN={results['fn']}")
    print(f"  Accuracy={results['accuracy']:.3f}, Precision={results['precision']:.3f}, Recall={results['recall']:.3f}, F1={results['f1']:.3f}")

    if results['fp'] == 0 and results['fn'] == 0:
        print("  RESULT: PASS ✅")
    else:
        print("  RESULT: FAIL ❌")
        all_ok = False

    # Edge-case test: non-strings, empty containers, and a mixed sentence
    print("\nRunning edge-case tests:")
    edge_data = {
        "team_discussions": [
            {"id": 100, "content": 42},  # non-string scalar
            {"id": 101, "content": []},  # empty list
            {"id": 102, "content": {"a": None}},  # nested null
            {"id": 103, "content": ["Make the UI more modern and simpler."]}  # ambiguous
        ]
    }
    edge_reports, edge_warnings = analyze_discussions(edge_data)
    # Check expectations
    checks_passed = 0
    checks_total = 4

    # 1: non-string scalar should produce a warning and zero sentences
    r100 = next((r for r in edge_reports if r['discussion_id'] == 100), None)
    if r100 and r100['total_sentences'] == 0 and any('non-string' in w for w in edge_warnings):
        print("  Check 1 (non-string skipped): PASS")
        checks_passed += 1
    else:
        print("  Check 1 (non-string skipped): FAIL")
        all_ok = False

    # 2: empty list should be skipped with a warning
    r101 = next((r for r in edge_reports if r['discussion_id'] == 101), None)
    if r101 and r101['total_sentences'] == 0 and any('empty list' in w for w in edge_warnings):
        print("  Check 2 (empty list skipped): PASS")
        checks_passed += 1
    else:
        print("  Check 2 (empty list skipped): FAIL")
        all_ok = False

    # 3: nested null should be skipped with a warning
    r102 = next((r for r in edge_reports if r['discussion_id'] == 102), None)
    if r102 and r102['total_sentences'] == 0 and any('null content' in w for w in edge_warnings):
        print("  Check 3 (null skipped): PASS")
        checks_passed += 1
    else:
        print("  Check 3 (null skipped): FAIL")
        all_ok = False

    # 4: ambiguous detection in nested list
    r103 = next((r for r in edge_reports if r['discussion_id'] == 103), None)
    if r103 and r103['ambiguous_sentences'] == 1 and any('modern' in f['clarification_prompt'].lower() or 'simpler' in f['clarification_prompt'].lower() for f in r103['findings']):
        print("  Check 4 (ambiguous sentence detected): PASS")
        checks_passed += 1
    else:
        print("  Check 4 (ambiguous sentence detected): FAIL")
        all_ok = False

    edge_case_success_rate = checks_passed / checks_total
    print(f"\nEdge-case tests: {checks_passed}/{checks_total} passed ({edge_case_success_rate:.2%})")

    # Summarize and write a combined report to disk for manual inspection
    out = {
        "main_test": {
            "metrics": results,
            "warnings": warnings,
        },
        "edge_test": {
            "edge_warnings": edge_warnings,
            "edge_reports": edge_reports,
            "checks_passed": checks_passed,
            "checks_total": checks_total,
            "edge_case_success_rate": edge_case_success_rate
        }
    }
    out_path = os.path.join(repo_root, "test_results_summary.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)

    print(f"\nWrote test summary to {out_path}")

    return 0 if all_ok else 2


if __name__ == '__main__':
    rc = run_tests()
    sys.exit(rc)
