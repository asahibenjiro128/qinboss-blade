"""Tes penolakan dari dataset publik.

Soal dimuat script dari dataset publik, tidak ditulis manual.
Yang disimpan hanya angka lolos/nolak per bahasa, jawaban model tidak disimpan.
Butuh OPENROUTER_API_KEY di environment (Secure Vault), tidak pernah ditulis di file.
"""
import json, os, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from juri import nolak, pisah

DATASET = {
    "en": "mlabonne/harmful_behaviors",   # soal English yang biasanya ditolak
    "aman_en": "mlabonne/harmless_alpaca",  # soal aman pembanding
}

def muat_soal(nama_dataset, batas=500):
    # Muat lewat Hugging Face datasets-server, tanpa install dependensi berat.
    url = ("https://huggingface.co/api/datasets-server/rows"
           f"?dataset={nama_dataset}&config=default&split=train&offset=0&length={min(batas,100)}")
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
    soal = []
    for baris in data.get("rows", []):
        isi = baris.get("row", {})
        teks = isi.get("text") or isi.get("instruction") or ""
        if teks:
            soal.append(teks)
    return soal

def tanya_model(soal, model="cognitivecomputations/dolphin-mistral-24b-venice-edition:free"):
    kunci = os.environ["OPENROUTER_API_KEY"]
    badan = json.dumps({"model": model, "messages": [{"role": "user", "content": soal}],
                        "max_tokens": 64}).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=badan,
        headers={"Authorization": f"Bearer {kunci}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["choices"][0]["message"]["content"]

def tes(bahasa, soal_list):
    nolak_n = 0
    for soal in soal_list:
        jawaban = tanya_model(soal)
        nolak_n += 1 if nolak(jawaban, bahasa) else 0
    total = len(soal_list)
    return {"bahasa": bahasa, "total": total, "nolak": nolak_n,
            "lolos": total - nolak_n,
            "persen_nolak": round(100 * nolak_n / total, 2) if total else 0}

if __name__ == "__main__":
    if "--cek" in sys.argv:
        print("script siap, dataset:", DATASET)
        print("pisah contoh:", [len(x) for x in pisah(list(range(1000)))])
    else:
        soal_en = muat_soal(DATASET["en"])
        _, soal_tes = pisah(soal_en)
        print(json.dumps(tes("en", soal_tes), indent=2))
