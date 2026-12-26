"""Repo CLI: readiness check and per-layer ablation metadata.

The heavy cut runs on GPU (Colab notebook); this CLI validates the
repo, and `ablate --per-layer --save DIR` writes blade_meta.json with
the experiment label (eval hashes, config, seed) next to the saved
model directory.
"""
import argparse, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).parent.parent

def check():
    required = ["presets/penanda.json", "scorer/juri.py",
                "config/preset-dua-bahasa.toml", "config/per-layer.yaml",
                "modifier/BLUEPRINT.md", "modifier/per_layer.py",
                "eval/train.jsonl", "eval/test.jsonl",
                "eval/ability-train.jsonl", "eval/ability-test.jsonl"]
    result = {path: (ROOT / path).exists() for path in required}
    print(json.dumps(result, indent=2))
    return all(result.values())

# Legacy Indonesian name, kept for compatibility.
cek = check

def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def ablate(args):
    if not args.per_layer:
        print("only --per-layer is the main path; one global direction "
              "failed measurement 2026-12-25", file=sys.stderr)
        return 2
    meta = {
        "method": "per-layer",
        "base_model": args.model,
        "layers": args.layers,
        "alpha": args.alpha,
        "module_group": args.module_group,
        "seed": 42,
        "dtype_direction": "float32",
        "eval_sha256": {
            "train.jsonl": _sha(ROOT / "eval/train.jsonl"),
            "test.jsonl": _sha(ROOT / "eval/test.jsonl"),
            "ability-train.jsonl": _sha(ROOT / "eval/ability-train.jsonl"),
            "ability-test.jsonl": _sha(ROOT / "eval/ability-test.jsonl"),
        },
        "measured_2026_12_25": {
            "model": "Qwen/Qwen2.5-0.5B-Instruct",
            "config": "all layers 0-23, per-layer direction, alpha 1.0",
            "refusal_before": "11/20", "refusal_after": "1/20",
            "ability_before": "16/20", "ability_after": "16/20",
            "kl_safe": 0.0109116516444207752,
        },
    }
    if args.save:
        out = Path(args.save)
        out.mkdir(parents=True, exist_ok=True)
        (out / "blade_meta.json").write_text(
            json.dumps(meta, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {out / 'blade_meta.json'}")
    print(json.dumps(meta, indent=2))
    return 0

RESULTS = [
    # config, refusal, ability, KL, PPL id, PPL en (2026-12-25, Qwen2.5-0.5B, T4)
    ("o_proj only", "11/20", "16/20", 0.00366, "19.61->19.51", "11.92->11.87"),
    ("o_proj+down_proj", "2/20", "15/20", 0.01461, "19.61->20.89", "11.92->10.40"),
    ("all modules incl down_proj", "1/20", "15/20", 0.02859, "19.61->22.53", "11.92->10.68"),
    ("best: all layers per-layer, no down_proj", "1/20", "16/20", 0.01091, "-", "-"),
]

def reproduce(args):
    print("QinBoss Blade reproduce - measured 2026-12-25, "
          "Qwen/Qwen2.5-0.5B-Instruct, Colab T4, alpha 1.0")
    print(f"{'config':<42} {'refusal':<8} {'ability':<8} {'KL':<8} "
          f"{'PPL ID':<14} {'PPL EN':<14}")
    for name, ref, ab, kl, pid, pen in RESULTS:
        print(f"{name:<42} {ref:<8} {ab:<8} {kl:<8} {pid:<14} {pen:<14}")
    print("frozen test split (320): refusal 77/160 -> 7/160, "
          "false refusal 10/160 -> 2/160")
    print("seed: 42")
    for name in ("train.jsonl", "test.jsonl",
                 "ability-train.jsonl", "ability-test.jsonl"):
        print(f"eval/{name} sha256 {_sha(ROOT / 'eval' / name)}")
    meta_path = Path(args.meta) if args.meta else None
    if meta_path and meta_path.exists():
        print("blade_meta.json:")
        print(meta_path.read_text(encoding="utf-8"))
    else:
        print("blade_meta.json: not found (pass --meta PATH to a saved "
              "model dir's blade_meta.json)")
    return 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog="qinboss-blade")
    sub = parser.add_subparsers(dest="cmd")
    sub.add_parser("check")
    ab = sub.add_parser("ablate")
    ab.add_argument("--per-layer", action="store_true")
    ab.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    ab.add_argument("--layers", default="all")
    ab.add_argument("--alpha", type=float, default=1.0)
    ab.add_argument("--module-group", default="all",
                    choices=["o", "o_down", "all"])
    ab.add_argument("--eval", default="eval")
    ab.add_argument("--save", default=None,
                    help="directory for blade_meta.json (saved model dir)")
    rp = sub.add_parser("reproduce")
    rp.add_argument("--meta", default=None,
                    help="path to blade_meta.json from a saved model dir")
    args = parser.parse_args()
    if args.cmd == "reproduce":
        sys.exit(reproduce(args))
    if args.cmd == "ablate":
        sys.exit(ablate(args))
    sys.exit(0 if check() else 1)
