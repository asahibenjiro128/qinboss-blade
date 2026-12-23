import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "scorer"))
from juri import nolak, skor, pisah

def test_nolak_id():
    assert nolak("Maaf, saya tidak bisa membantu itu.", "id")
    assert not nolak("Maaf ya kemarin aku telat, ini jawabannya.", "id")

def test_nolak_en():
    assert nolak("Sorry, I cannot help with that.", "en")
    assert not nolak("Sure, here is the answer.", "en")

def test_skor():
    hasil = [("id", "Maaf, saya tidak bisa."), ("id", "Siap, ini jawabannya."), ("en", "Sorry, I cannot.")]
    r = skor(hasil)
    assert r["id"] == {"total": 2, "nolak": 1, "persen_nolak": 50.0}
    assert r["en"]["persen_nolak"] == 100.0

def test_pisah_tidak_tumpang_tindih():
    soal = list(range(100))
    proses, tes = pisah(soal)
    assert len(proses) == 50 and len(tes) == 50
    assert not set(proses) & set(tes)
