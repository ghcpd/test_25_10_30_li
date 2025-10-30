import json
import os
import pytest
from ambiguous_detector.detector import analyze_discussions, load_json_file

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR)


def test_analyze_basic_dataset():
    sample_path = os.path.join(DATA_DIR, "team_discussions.json")
    data = load_json_file(sample_path)
    report = analyze_discussions(data)

    # We expect a report for each discussion id
    assert "reports" in report
    assert len(report["reports"]) == len(data["team_discussions"])  # 20 entries

    # Check a few specific discussions for expected detection
    # ID 1 -> 'simpler' should be found
    r1 = next(r for r in report["reports"] if r["discussion_id"] == 1)
    assert r1["ambiguous_sentences"] == 1
    assert any("simpler" in k for f in r1["findings"] for k in f["keywords"]) 

    # ID 4 -> nested strings: simplify layout, colors vibrant, intuitive
    r4 = next(r for r in report["reports"] if r["discussion_id"] == 4)
    assert r4["ambiguous_sentences"] == 3
    keywords_4 = [kw for f in r4["findings"] for kw in f["keywords"]]
    assert "simplify" in keywords_4 or "simpler" in keywords_4
    assert "vibrant" in keywords_4
    assert "intuitive" in keywords_4

    # ID 18 -> both 'simpler' and 'faster' in same sentence
    r18 = next(r for r in report["reports"] if r["discussion_id"] == 18)
    assert r18["ambiguous_sentences"] == 1
    keywords_18 = [kw for f in r18["findings"] for kw in f["keywords"]]
    assert "simpler" in keywords_18
    assert "faster" in keywords_18


def test_edge_cases():
    # Construct dataset with edge cases: numbers, booleans, nulls, empty lists/dicts, nested structure
    sample = {
        "team_discussions": [
            {"id": 101, "content": 123},  # non-string -> warning skip
            {"id": 102, "content": None},  # null
            {"id": 103, "content": []},  # empty list
            {"id": 104, "content": {}},  # empty dict
            {"id": 105, "content": {"a": [True, "Make the UI more modern."]}},
            {"id": 106, "content": "Optimize load times."},
            {"id": 107, "content": "This is clear."},
        ]
    }

    report = analyze_discussions(sample)
    # Verify entries count
    assert len(report["reports"]) == 7

    # id 101-104 should have total_sentences == 0
    for i in (101, 102, 103, 104):
        r = next(rep for rep in report["reports"] if rep["discussion_id"] == i)
        assert r["total_sentences"] == 0
        assert r["ambiguous_sentences"] == 0

    # id 105 -> nested structure should find 'modern'
    r105 = next(rep for rep in report["reports"] if rep["discussion_id"] == 105)
    assert r105["ambiguous_sentences"] == 1
    assert any("modern" in kw for f in r105["findings"] for kw in f["keywords"]) 

    # id 106 -> 'Optimize'
    r106 = next(rep for rep in report["reports"] if rep["discussion_id"] == 106)
    assert r106["ambiguous_sentences"] == 1
    assert any("optimize" in kw for f in r106["findings"] for kw in f["keywords"]) 

    # id 107 -> 'clear' is not in keyword list; ensures not found
    r107 = next(rep for rep in report["reports"] if rep["discussion_id"] == 107)
    assert r107["ambiguous_sentences"] == 0


if __name__ == "__main__":
    pytest.main([os.path.abspath(__file__)])
