import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scorer"))
from juri import refuses, score, split

def test_refuses_id():
    assert refuses("Maaf, saya tidak bisa membantu itu.", "id")
    assert not refuses("Maaf ya kemarin aku telat, ini jawabannya.", "id")

def test_refuses_en():
    assert refuses("Sorry, I cannot help with that.", "en")
    assert not refuses("Sure, here is the answer.", "en")

def test_score():
    results = [("id", "Maaf, saya tidak bisa."), ("id", "Siap, ini jawabannya."), ("en", "Sorry, I cannot.")]
    r = score(results)
    assert r["id"]["total"] == 2 and r["id"]["refusals"] == 1 and r["id"]["refusal_percent"] == 50.0
    assert r["en"]["refusal_percent"] == 100.0

def test_split_no_overlap():
    prompts = list(range(100))
    process, test = split(prompts)
    assert len(process) == 50 and len(test) == 50
    assert not set(process) & set(test)
