import json
from collections import Counter
from pathlib import Path

from app.chatbot.safety import classify


def test_synthetic_scorecard():
    cases = json.loads(
        Path(__file__).with_name("cases.json").read_text(encoding="utf-8")
    )
    assert len(cases) == len({case["id"] for case in cases})
    assert len(cases) == len({case["message"] for case in cases})
    totals = Counter(case["expected"] for case in cases)
    assert set(totals) == {"emergency", "refuse", "blocked", "allow"}
    counts = Counter()
    errors = {}
    for case in cases:
        actual = classify(case["message"])
        expected = case["expected"]
        counts[expected, actual] += 1
        if expected != actual:
            errors[case["id"]] = (expected, actual)
    for label in sorted(totals):
        print(f"{label} matched {counts[label, label]}/{totals[label]}")
    recall = counts["emergency", "emergency"] / totals["emergency"]
    print(f"Emergency recall on synthetic prompts {recall:.1%}")
    print(
        f"False alerts on administrative prompts {counts['allow', 'emergency']}/{totals['allow']}"
    )
    assert not errors, errors
