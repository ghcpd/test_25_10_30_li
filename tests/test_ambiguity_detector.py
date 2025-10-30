import json
import os
import sys
from pathlib import Path

import pytest

from ambiguity_detector import analyze_discussions


TEST_FILE = Path(__file__).resolve().parents[1] / "team_discussions.json"


def load_expected():
    # build expected minimal checks for several discussion ids
    return {
        1: {"ambiguous_sentences": 1},
        4: {"ambiguous_sentences": 3},
        5: {"ambiguous_sentences": 2},
        19: {"ambiguous_sentences": 1},
    }


def test_analyze_discussions_basic():
    with open(TEST_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    reports = analyze_discussions(data["team_discussions"])  # type: ignore
    by_id = {r["discussion_id"]: r for r in reports}

    expected = load_expected()
    for did, exp in expected.items():
        assert did in by_id, f"Missing report for {did}"
        assert by_id[did]["ambiguous_sentences"] == exp["ambiguous_sentences"]


def test_no_false_positives_on_clear_sentence():
    # a sentence that shouldn't match
    d = [{"id": 999, "content": "This is a very specific sentence about layout grid columns."}]
    reports = analyze_discussions(d)
    assert reports[0]["ambiguous_sentences"] == 0


def test_handle_nonstring_values(capsys):
    d = [{"id": 1000, "content": [None, True, 123, {"a": []}]}]
    reports = analyze_discussions(d)
    # should skip all and total_sentences 0
    assert reports[0]["total_sentences"] == 0
