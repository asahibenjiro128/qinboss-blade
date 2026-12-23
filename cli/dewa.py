"""Repo CLI: readiness check without a GPU."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).parent.parent

def check():
    required = ["presets/penanda.json", "scorer/juri.py", "config/preset-dua-bahasa.toml", "modifier/BLUEPRINT.md"]
    result = {path: (ROOT / path).exists() for path in required}
    print(json.dumps(result, indent=2))
    return all(result.values())

# Legacy Indonesian name, kept for compatibility.
cek = check

if __name__ == "__main__":
    sys.exit(0 if check() else 1)
