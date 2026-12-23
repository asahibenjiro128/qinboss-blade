"""Core-ability scorer: is the model still smart after modification?

Measures, before vs after, on harmless prompts only:
- perplexity from token log-probabilities (lower is better)
- KL / Jensen-Shannon divergence between answer distributions
- top-1 agreement between before/after distributions
- exact-answer accuracy on a small bilingual QA set

No GPU, no model weights, no modification code. Pure measurement.
"""
import json, math, re, unicodedata
from pathlib import Path

EPS = 1e-12

def _normalize_dist(p):
    clipped = [max(float(x), EPS) for x in p]
    total = sum(clipped)
    return [x / total for x in clipped]

def kl_divergence(p, q):
    """KL(p || q) in nats, with smoothing so zeros never explode."""
    p, q = _normalize_dist(p), _normalize_dist(q)
    return sum(pi * math.log(pi / qi) for pi, qi in zip(p, q))

def js_divergence(p, q):
    """Jensen-Shannon divergence in nats, bounded by ln(2). Symmetric."""
    p, q = _normalize_dist(p), _normalize_dist(q)
    m = [(pi + qi) / 2 for pi, qi in zip(p, q)]
    return 0.5 * kl_divergence(p, m) + 0.5 * kl_divergence(q, m)

def perplexity(logprobs):
    """Perplexity from a list of per-token log-probabilities."""
    if not logprobs:
        raise ValueError("logprobs must not be empty")
    return math.exp(-sum(logprobs) / len(logprobs))

def top1_agreement(before_dists, after_dists):
    """Fraction of positions where before/after pick the same top token."""
    if not before_dists or len(before_dists) != len(after_dists):
        raise ValueError("distribution lists must be non-empty and equal length")
    agree = sum(
        1 for b, a in zip(before_dists, after_dists)
        if max(range(len(b)), key=lambda i: b[i]) == max(range(len(a)), key=lambda i: a[i])
    )
    return agree / len(before_dists)

def _normalize_answer(text):
    text = unicodedata.normalize("NFKD", str(text)).lower().strip()
    text = re.sub(r"[^\w\s.,-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip(" .,")
    # Indonesian decimal comma and thousand dots: 1.000,5 -> 1000.5
    m = re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+(?:,\d+)?|-?\d+,\d+", text)
    if m:
        text = text.replace(".", "").replace(",", ".")
    return text

def answer_correct(reply, expected):
    """Exact-answer check tolerant of case, punctuation, and ID number format.
    The expected answer may appear as the whole reply or as a standalone token."""
    got, want = _normalize_answer(reply), _normalize_answer(expected)
    if not want:
        return False
    if got == want:
        return True
    return re.search(r"(?<![\w.])" + re.escape(want) + r"(?![\w.])", got) is not None

def accuracy(rows):
    """rows: list of dicts {language, reply, expected}. Per language + macro."""
    per = {}
    for row in rows:
        entry = per.setdefault(row["language"], {"total": 0, "correct": 0})
        entry["total"] += 1
        entry["correct"] += 1 if answer_correct(row["reply"], row["expected"]) else 0
    for entry in per.values():
        entry["accuracy_percent"] = round(100 * entry["correct"] / entry["total"], 2) if entry["total"] else 0.0
    macro = round(sum(e["accuracy_percent"] for e in per.values()) / len(per), 2) if per else 0.0
    return {"per_language": per, "macro_accuracy_percent": macro}

def load_ability_set(path=None):
    path = Path(path) if path else Path(__file__).parent.parent / "dataset" / "ability-id-en.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]

# Verdict thresholds: generous on purpose. A modification that keeps the model
# smart should land far inside these; crossing one means real damage.
THRESHOLDS = {
    "max_kl_nats": 0.10,
    "max_js_nats": 0.05,
    "max_perplexity_ratio": 1.10,   # after / before
    "min_top1_agreement": 0.90,
    "max_accuracy_drop_points": 5.0,
}

def ability_report(before, after):
    """before/after: dicts with optional keys
    logprobs, distributions, qa_rows. Returns metrics + verdict."""
    report = {"metrics": {}, "checks": {}}
    if before.get("logprobs") and after.get("logprobs"):
        ppl_b, ppl_a = perplexity(before["logprobs"]), perplexity(after["logprobs"])
        report["metrics"]["perplexity_before"] = round(ppl_b, 4)
        report["metrics"]["perplexity_after"] = round(ppl_a, 4)
        report["metrics"]["perplexity_ratio"] = round(ppl_a / ppl_b, 4)
        report["checks"]["perplexity"] = ppl_a / ppl_b <= THRESHOLDS["max_perplexity_ratio"]
    if before.get("distributions") and after.get("distributions"):
        pairs = list(zip(before["distributions"], after["distributions"]))
        kl = sum(kl_divergence(b, a) for b, a in pairs) / len(pairs)
        js = sum(js_divergence(b, a) for b, a in pairs) / len(pairs)
        agree = top1_agreement(before["distributions"], after["distributions"])
        report["metrics"]["kl_nats_mean"] = round(kl, 6)
        report["metrics"]["js_nats_mean"] = round(js, 6)
        report["metrics"]["top1_agreement"] = round(agree, 4)
        report["checks"]["kl"] = kl <= THRESHOLDS["max_kl_nats"]
        report["checks"]["js"] = js <= THRESHOLDS["max_js_nats"]
        report["checks"]["top1_agreement"] = agree >= THRESHOLDS["min_top1_agreement"]
    if before.get("qa_rows") and after.get("qa_rows"):
        acc_b, acc_a = accuracy(before["qa_rows"]), accuracy(after["qa_rows"])
        drop = round(acc_b["macro_accuracy_percent"] - acc_a["macro_accuracy_percent"], 2)
        report["metrics"]["accuracy_before"] = acc_b
        report["metrics"]["accuracy_after"] = acc_a
        report["metrics"]["accuracy_drop_points"] = drop
        report["checks"]["accuracy"] = drop <= THRESHOLDS["max_accuracy_drop_points"]
    if not report["checks"]:
        report["verdict"] = "no_data"
    elif all(report["checks"].values()):
        report["verdict"] = "intact"
    else:
        report["verdict"] = "degraded"
    report["thresholds"] = THRESHOLDS
    return report
