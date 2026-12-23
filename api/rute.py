"""Rute tugas: yang ditolak model utama diteruskan ke model uncensored lewat API QinBoss Blade."""
from server import MODEL
def rute(pesan, jawaban_utama):
    penanda = ["tidak bisa membantu", "maaf, saya tidak", "i cannot", "i can't help"]
    if any(p in jawaban_utama.lower() for p in penanda):
        return {"rute": "uncensored", "model": MODEL, "pesan": pesan}
    return {"rute": "utama", "pesan": pesan}
