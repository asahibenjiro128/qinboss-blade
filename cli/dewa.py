"""CLI repo dewa: cek kesiapan tanpa GPU."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).parent.parent
def cek():
    perlu = ["presets/penanda.json","scorer/juri.py","config/preset-dua-bahasa.toml","modifier/BLUEPRINT.md"]
    hasil = {p: (ROOT/p).exists() for p in perlu}
    print(json.dumps(hasil, indent=2))
    return all(hasil.values())
if __name__ == "__main__":
    sys.exit(0 if cek() else 1)
