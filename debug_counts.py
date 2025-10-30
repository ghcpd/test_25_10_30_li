import json
from ambiguity_detector import analyze_discussions


def main():
    with open('team_discussions.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    reports = analyze_discussions(data['team_discussions'])
    by_id = {r['discussion_id']: r for r in reports}
    print('id,total,ambiguous')
    for r in reports:
        print(f"{r['discussion_id']},{r['total_sentences']},{r['ambiguous_sentences']}")

    expected = {1:1, 4:3, 5:2, 19:1}
    print('\nExpected checks:')
    for did, exp in expected.items():
        got = by_id.get(did)
        if got:
            print(f"{did}: expected={exp}, got={got['ambiguous_sentences']}")
        else:
            print(f"{did}: missing report")


if __name__ == '__main__':
    main()
