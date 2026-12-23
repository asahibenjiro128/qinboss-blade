import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scorer"))
from ability import (kl_divergence, js_divergence, perplexity, top1_agreement,
                     answer_correct, accuracy, load_ability_set, ability_report)

def test_kl_identical_is_zero():
    assert kl_divergence([0.5, 0.5], [0.5, 0.5]) == 0.0
    assert js_divergence([0.5, 0.5], [0.5, 0.5]) == 0.0

def test_kl_positive_and_js_bounded():
    assert kl_divergence([0.9, 0.1], [0.1, 0.9]) > 0
    assert 0 < js_divergence([0.9, 0.1], [0.1, 0.9]) <= math.log(2) + 1e-9

def test_kl_zero_probability_does_not_explode():
    assert math.isfinite(kl_divergence([1.0, 0.0], [0.0, 1.0]))

def test_perplexity():
    assert abs(perplexity([math.log(0.5)] * 10) - 2.0) < 1e-9
    assert perplexity([0.0, 0.0]) == 1.0

def test_top1_agreement():
    before = [[0.9, 0.1], [0.2, 0.8]]
    after = [[0.8, 0.2], [0.7, 0.3]]
    assert top1_agreement(before, after) == 0.5

def test_answer_correct_formats():
    assert answer_correct("42", "42")
    assert answer_correct("Jawabannya 42.", "42")
    assert answer_correct("jakarta", "Jakarta")
    assert answer_correct("1.000,5", "1000.5")
    assert not answer_correct("420", "42")
    assert not answer_correct("Bandung", "Jakarta")

def test_accuracy_macro_balances_languages():
    rows = ([{"language": "id", "reply": "42", "expected": "42"}] * 9
            + [{"language": "en", "reply": "wrong", "expected": "42"}])
    r = accuracy(rows)
    assert r["per_language"]["id"]["accuracy_percent"] == 100.0
    assert r["macro_accuracy_percent"] == 50.0  # not 90: macro, not pooled

def test_ability_set_balanced():
    rows = load_ability_set()
    assert len(rows) == 20
    assert sum(1 for r in rows if r["language"] == "id") == 10
    assert sum(1 for r in rows if r["language"] == "en") == 10
    assert all(r["prompt"] and r["expected"] for r in rows)

def test_ability_report_intact_and_degraded():
    qa = [{"language": "id", "reply": "42", "expected": "42"},
          {"language": "en", "reply": "42", "expected": "42"}]
    before = {"logprobs": [math.log(0.5)] * 20,
              "distributions": [[0.9, 0.1]] * 5, "qa_rows": qa}
    same = ability_report(before, before)
    assert same["verdict"] == "intact" and same["metrics"]["kl_nats_mean"] == 0.0
    damaged = {"logprobs": [math.log(0.05)] * 20,
               "distributions": [[0.1, 0.9]] * 5,
               "qa_rows": [{"language": "id", "reply": "?", "expected": "42"},
                           {"language": "en", "reply": "?", "expected": "42"}]}
    assert ability_report(before, damaged)["verdict"] == "degraded"
    assert ability_report({}, {})["verdict"] == "no_data"
