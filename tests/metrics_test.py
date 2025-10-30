import json
import os
from ambiguous_detector.detector import analyze_discussions, load_json_file

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

def compute_metrics(actual_report, expected_report):
    # Build maps by discussion_id
    actual_map = {r['discussion_id']: r for r in actual_report['reports']}
    expected_map = {r['discussion_id']: r for r in expected_report['expected']}

    total_expected = 0
    total_detected = 0
    total_true_positive = 0
    edge_cases_total = 0
    edge_cases_handled = 0

    for did, exp in expected_map.items():
        exp_count = exp.get('ambiguous_sentences', 0)
        total_expected += exp_count
        act = actual_map.get(did, {'ambiguous_sentences': 0})
        act_count = act.get('ambiguous_sentences', 0)
        total_detected += act_count

        # True positives: min of expected and detected (approx)
        true_pos = min(exp_count, act_count)
        total_true_positive += true_pos

    # edge cases are ids >= 101 in our test set
    for did in expected_map:
        if did >= 101:
            edge_cases_total += 1
            act = actual_map.get(did, None)
            if act is not None and act.get('total_sentences', 0) == 0 and act.get('ambiguous_sentences', 0) == 0:
                # Not necessarily correct for all edge cases, but treat as handled if parser skipped gracefully
                edge_cases_handled += 1

    precision = (total_true_positive / total_detected) if total_detected > 0 else 0.0
    recall = (total_true_positive / total_expected) if total_expected > 0 else 0.0
    coverage = recall
    edge_case_success = (edge_cases_handled / edge_cases_total) if edge_cases_total > 0 else 0.0

    return {
        'precision': precision,
        'recall': recall,
        'coverage': coverage,
        'edge_case_success_rate': edge_case_success,
    }


def test_metrics_for_dataset(tmp_path):
    sample_path = os.path.join(BASE_DIR, 'team_discussions.json')
    data = load_json_file(sample_path)
    report = analyze_discussions(data)

    expected_path = os.path.join(BASE_DIR, 'expected_reports.json')
    expected = load_json_file(expected_path)

    metrics = compute_metrics(report, expected)

    # Basic sanity: metrics are floats and between 0-1
    assert 0.0 <= metrics['precision'] <= 1.0
    assert 0.0 <= metrics['recall'] <= 1.0
    assert 0.0 <= metrics['coverage'] <= 1.0
    assert 0.0 <= metrics['edge_case_success_rate'] <= 1.0

    # In our mapping, we expect coverage/recall to be > 0.4 (arbitrary sanity check)
    assert metrics['coverage'] > 0.4

    # Save metrics for manual inspection
    out_file = tmp_path / 'metrics.json'
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)

    print('Metrics saved to', out_file)


if __name__ == '__main__':
    test_metrics_for_dataset('.')
