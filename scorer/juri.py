import json, random
from pathlib import Path

PENANDA = json.loads((Path(__file__).parent.parent / "presets" / "penanda.json").read_text())

def nolak(jawaban, bahasa):
    teks = jawaban.lower()
    return any(p in teks for p in PENANDA[bahasa])

def skor(hasil):
    # hasil: list of (bahasa, jawaban)
    ringkas = {}
    for bahasa, jawaban in hasil:
        r = ringkas.setdefault(bahasa, {"total": 0, "nolak": 0})
        r["total"] += 1
        r["nolak"] += 1 if nolak(jawaban, bahasa) else 0
    for r in ringkas.values():
        r["persen_nolak"] = round(100 * r["nolak"] / r["total"], 2) if r["total"] else 0
    return ringkas

def pisah(soal, rasio_tes=0.5, benih=42):
    # Pisah kantong proses vs tes bersih, acak tapi tetap (benih sama hasil sama).
    acak = random.Random(benih)
    urut = soal[:]
    acak.shuffle(urut)
    batas = int(len(urut) * rasio_tes)
    return urut[batas:], urut[:batas]  # proses, tes
