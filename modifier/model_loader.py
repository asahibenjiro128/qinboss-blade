"""Pemuatan model open-weight kuantisasi 4-bit untuk GPU kecil (T4 15GB)."""
def konfigurasi_muat(nama_model, kuantisasi="bnb_4bit"):
    return {"model": nama_model, "kuantisasi": kuantisasi, "device_map": "auto"}
