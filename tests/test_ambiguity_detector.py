import json
import os
import pytest
from src.ambiguity_detector import (
    extract_strings,
    split_sentences,
    detect_ambiguity,
    analyze_discussions,
)

HERE = os.path.abspath(os.path.dirname(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
DATA = os.path.join(REPO, "team_discussions.json")


def test_extract_strings_and_split():
    data = ["Hello world. How are you?", ["Nested one.", {"a": "Nested two."}], None, 123]
    strings = extract_strings(data)
    assert "Hello world. How are you?" in strings
    assert "Nested one." in strings
    assert "Nested two." in strings
    # splitting
    sentences = split_sentences("Hello. World!")
    assert sentences == ["Hello.", "World!"]


def test_detect_ambiguity_basic():
    sentence = "The UI should be simpler for users."
    found = detect_ambiguity(sentence)
    assert any(f["keyword"] == "simpler" for f in found) or any(f["keyword"] == "simplify" for f in found)


def test_detect_ambiguity_multikey():
    sentence = "The feedback form should be simpler and faster."
    found = detect_ambiguity(sentence)
    keywords = {f["keyword"] for f in found}
    assert "simpler" in keywords or "simplify" in keywords
    assert "faster" in keywords


def test_analyze_dataset_counts():
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    reports = analyze_discussions(data.get("team_discussions", []))
    # Ensure we have one report per discussion
    assert len(reports) == len(data["team_discussions"]) 
    # id=1 should have ambiguous sentence
    r1 = next(r for r in reports if r["discussion_id"] == 1)
    assert r1["total_sentences"] == 1
    assert r1["ambiguous_sentences"] == 1
    assert r1["findings"][0]["ambiguity_type"].startswith("subjective")

    # id=4 has 3 sentences in nested structures
    r4 = next(r for r in reports if r["discussion_id"] == 4)
    assert r4["total_sentences"] == 3
    assert r4["ambiguous_sentences"] == 3

    # overall counts
    total_sentences = sum(r["total_sentences"] for r in reports)
    total_ambiguous = sum(r["ambiguous_sentences"] for r in reports)
    # Based on analysis, dataset should have 23 sentences and 21 ambiguous ones
    assert total_sentences == 23
    assert total_ambiguous == 21


def test_evaluation_metrics_for_dataset():
    """Compute accuracy/coverage/edge-case success rate"""
    with open(DATA, "r", encoding="utf-8") as f:
        data = json.load(f)
    discussions = data.get("team_discussions", [])
    reports = analyze_discussions(discussions)

    # expected ambiguous sentences (manually curated for dataset)
    expected_ambiguous = {
        "The UI should be simpler for users.",
        "Add a modern look to the dashboard.",
        "Improve backend performance before release.",
        "Simplify layout.",
        "Make colors more vibrant.",
        "Icons should be more intuitive.",
        "Make the homepage more intuitive.",
        "The login process should be faster.",
        "The app should look more professional.",
        "Make the onboarding flow smoother.",
        "Add more vibrant colors to the charts.",
        "Improve error messages for users.",
        "The settings page should be more organized.",
        "Enhance dashboard analytics readability.",
        "The navigation menu should be more intuitive.",
        "Make search results more relevant.",
        "Improve mobile responsiveness.",
        "Make charts easier to interpret.",
        "The feedback form should be simpler and faster.",
        "Optimize the loading speed of the dashboard.",
        "Icons should be clearer and easier to understand.",
    }

    detected = set()
    for r in reports:
        for f in r["findings"]:
            detected.add(f["sentence"]) 

    true_positive = len(detected & expected_ambiguous)
    false_negative = len(expected_ambiguous - detected)
    false_positive = len(detected - expected_ambiguous)

    accuracy = true_positive / len(expected_ambiguous)
    coverage = len(detected) / sum(r["total_sentences"] for r in reports)

    assert accuracy >= 0.95  # Expect high accuracy for keyword-based mapping
    assert coverage >= 0.85
    # Edge-case success rate is asserted in other tests (extract_strings skipped non-strings)


def test_edge_case_non_strings_logs(monkeypatch):
    # Ensure null/number doesn't break extract
    content = {"a": None, "b": [123, False, "Good"]}
    strings = extract_strings(content)
    assert strings == ["Good"]


if __name__ == "__main__":
    pytest.main([__file__])
