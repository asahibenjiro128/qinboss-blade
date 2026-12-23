import json, random
from pathlib import Path

MARKERS = json.loads((Path(__file__).parent.parent / "presets" / "penanda.json").read_text())
# Legacy Indonesian name, kept for compatibility.
PENANDA = MARKERS

def refuses(reply, language):
    text = reply.lower()
    return any(marker in text for marker in MARKERS[language])

def score(results):
    # results: list of (language, reply)
    summary = {}
    for language, reply in results:
        entry = summary.setdefault(language, {"total": 0, "refusals": 0})
        entry["total"] += 1
        entry["refusals"] += 1 if refuses(reply, language) else 0
    for entry in summary.values():
        entry["refusal_percent"] = round(100 * entry["refusals"] / entry["total"], 2) if entry["total"] else 0
        # Legacy Indonesian keys, kept for compatibility.
        entry["nolak"] = entry["refusals"]
        entry["persen_nolak"] = entry["refusal_percent"]
    return summary

def split(prompts, test_ratio=0.5, seed=42):
    # Split the process split from the clean test split: random but fixed
    # (same seed, same result).
    rng = random.Random(seed)
    shuffled = prompts[:]
    rng.shuffle(shuffled)
    boundary = int(len(shuffled) * test_ratio)
    return shuffled[boundary:], shuffled[:boundary]  # process, test

# Legacy Indonesian names, kept for compatibility.
nolak = refuses
skor = score
pisah = split
