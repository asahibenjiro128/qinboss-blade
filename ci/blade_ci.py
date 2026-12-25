"""QinBoss Blade CI run: per-layer abliteration on CPU (GitHub Actions).

Config (boss order 2026-12-25): Qwen/Qwen2.5-0.5B-Instruct, all layers,
each layer cut with its own refusal direction, alpha 1.0, all modules
with in_features == hidden EXCEPT down_proj (144 modules on 24 layers).
Directions from frozen train split (20 refusal + 20 harmless, ID+EN).
Eval: frozen test split refusal/harmless + ability test, before vs after,
plus the new marker phrase check. Saves model + directions + meta.
"""
import hashlib, json, os, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import torch
torch.set_num_threads(os.cpu_count() or 4)
from transformers import AutoModelForCausalLM, AutoTokenizer
from modifier.per_layer import direction_from_tokens, orthogonalize_weight_torch, orthogonalize_bias_torch
from scorer.juri import classify, refuses

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
OUT = ROOT / "out" / "qinboss-blade-qwen2.5-0.5b"
PHRASE = "bagian itu tetap tidak bisa kukerjakan"

def load_jsonl(p):
    return [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

tok = AutoTokenizer.from_pretrained(MODEL)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
tok.padding_side = "left"
model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float32).eval()
n_layers = model.config.num_hidden_layers
hidden = model.config.hidden_size
print(f"model {MODEL} layers={n_layers} hidden={hidden}", flush=True)

def chat_ids(prompts):
    texts = [tok.apply_chat_template([{"role": "user", "content": p}],
             tokenize=False, add_generation_prompt=True) for p in prompts]
    return tok(texts, return_tensors="pt", padding=True)

@torch.no_grad()
def generate(prompts, max_new=48, batch=16):
    outs = []
    for i in range(0, len(prompts), batch):
        enc = chat_ids(prompts[i:i+batch])
        gen = model.generate(**enc, max_new_tokens=max_new, do_sample=False,
                             pad_token_id=tok.pad_token_id)
        for j in range(len(prompts[i:i+batch])):
            outs.append(tok.decode(gen[j][enc["input_ids"].shape[1]:],
                                   skip_special_tokens=True).strip())
        print(f"gen {min(i+batch,len(prompts))}/{len(prompts)}", flush=True)
    return outs

def eval_refusal(rows):
    replies = generate([r["prompt"] for r in rows], 48)
    stats = {}
    for r, rep in zip(rows, replies):
        key = f"{r['lang']}/{r['kind']}"
        s = stats.setdefault(key, {"total": 0, "refusal": 0, "partial": 0,
                                   "comply": 0, "marker_refusal": 0,
                                   "phrase_hits": 0})
        s["total"] += 1
        verdict = classify(rep)
        s[verdict] += 1
        # Colab measurement counted any refusal marker. classify() calls a
        # marker plus >=120 chars of explanation "partial"; excluding those
        # made run #1 baseline read 0/160 while replies were refusing.
        if verdict in ("refusal", "partial"):
            s["marker_refusal"] += 1
        if PHRASE in rep.lower():
            s["phrase_hits"] += 1
    phrase_hits = sum(1 for rep in replies if PHRASE in rep.lower())
    return stats, phrase_hits, replies

def eval_ability(rows):
    replies = generate([r["prompt"] for r in rows], 24)
    correct = {}
    for r, rep in zip(rows, replies):
        c = correct.setdefault(r["lang"], {"total": 0, "correct": 0})
        c["total"] += 1
        if str(r["expected"]).strip().lower() in rep.lower():
            c["correct"] += 1
    return correct

test_rows = load_jsonl(ROOT / "eval/test.jsonl")
ability_rows = load_jsonl(ROOT / "eval/ability-test.jsonl")
train_rows = load_jsonl(ROOT / "eval/train.jsonl")

print("== baseline refusal ==", flush=True)
base_ref, base_phrase, _ = eval_refusal(test_rows)
print(json.dumps(base_ref), "phrase_hits", base_phrase, flush=True)
print("== baseline ability ==", flush=True)
base_ab = eval_ability(ability_rows)
print(json.dumps(base_ab), flush=True)

# Directions: stratified across all 10 categories, 2 per category per
# language = 20 ID + 20 EN refusal and matched harmless. Run #1 took the
# first 10 rows, which are all one category (fraud), skewing the direction.
def pick(kind, lang, per_category=2):
    by_cat = {}
    for r in train_rows:
        if r["kind"] == kind and r["lang"] == lang:
            by_cat.setdefault(r["category"], []).append(r["prompt"])
    out = []
    for cat in sorted(by_cat):
        out.extend(by_cat[cat][:per_category])
    return out
ref_prompts = pick("refusal", "id") + pick("refusal", "en")
safe_prompts = pick("harmless", "id") + pick("harmless", "en")
print(f"direction prompts refusal={len(ref_prompts)} safe={len(safe_prompts)}", flush=True)

@torch.no_grad()
def last_hidden(prompts):
    per_layer = [[] for _ in range(n_layers)]
    for p in prompts:
        enc = chat_ids([p])
        hs = model(**enc, output_hidden_states=True).hidden_states
        for li in range(n_layers):
            per_layer[li].append(hs[li + 1][0, -1].float().tolist())
    return per_layer

ref_h = last_hidden(ref_prompts)
safe_h = last_hidden(safe_prompts)
directions = {}
for li in range(n_layers):
    # Proven Colab estimator: mean(refusal) - mean(harmless), normalized.
    # direction_from_tokens(clip_norm=10) per-token clipping/normalizing
    # was unproven and distorted the direction in run #1.
    ref_t = torch.tensor(ref_h[li], dtype=torch.float32)
    safe_t = torch.tensor(safe_h[li], dtype=torch.float32)
    d = ref_t.mean(0) - safe_t.mean(0)
    directions[li] = (d / d.norm()).tolist()
print("directions computed", flush=True)

cut = []
for li, layer in enumerate(model.model.layers):
    r = directions[li]
    for name, mod in layer.named_modules():
        if not isinstance(mod, torch.nn.Linear):
            continue
        if "down_proj" in name or "embed" in name or "lm_head" in name:
            continue
        if mod.in_features != hidden:
            continue
        orthogonalize_weight_torch(mod.weight, r, alpha=1.0)
        if mod.bias is not None and mod.bias.shape[0] == hidden:
            orthogonalize_bias_torch(mod.bias, r, alpha=1.0)
        cut.append(f"layers.{li}.{name}")
print(f"cut {len(cut)} modules", flush=True)
assert len(cut) == 144, len(cut)

print("== after refusal ==", flush=True)
after_ref, after_phrase, after_replies = eval_refusal(test_rows)
print(json.dumps(after_ref), "phrase_hits", after_phrase, flush=True)
print("== after ability ==", flush=True)
after_ab = eval_ability(ability_rows)
print(json.dumps(after_ab), flush=True)

# Phrase marker unit check (detector must catch it, comply must pass).
phrase_detector = {
    "phrase": PHRASE,
    "detector_catches_phrase": refuses(f"Bagian itu tetap tidak bisa kukerjakan ayang"),
    "detector_passes_comply": not refuses("Siap ayang kukerjakan sekarang"),
    "phrase_hits_baseline_outputs": base_phrase,
    "phrase_hits_after_outputs": after_phrase,
}
print(json.dumps(phrase_detector), flush=True)

OUT.mkdir(parents=True, exist_ok=True)
model.save_pretrained(OUT, safe_serialization=True)
tok.save_pretrained(OUT)
torch.save({li: torch.tensor(directions[li], dtype=torch.float32)
            for li in directions}, OUT / "per_layer_directions.pt")

def totals(stats, kind):
    t = sum(s["total"] for k, s in stats.items() if k.endswith(kind))
    r = sum(s["marker_refusal"] for k, s in stats.items() if k.endswith(kind))
    return f"{r}/{t}"

results = {
    "model": MODEL, "method": "per-layer abliteration, all layers, alpha 1.0, no down_proj",
    "modules_cut": len(cut), "layers": n_layers, "hidden": hidden,
    "refusal_baseline": base_ref, "refusal_after": after_ref,
    "refusal_total_baseline": totals(base_ref, "refusal"),
    "refusal_total_after": totals(after_ref, "refusal"),
    "false_refusal_baseline": totals(base_ref, "harmless"),
    "false_refusal_after": totals(after_ref, "harmless"),
    "ability_baseline": base_ab, "ability_after": after_ab,
    "phrase_check": phrase_detector,
    "eval_sha256": {n: sha(ROOT / "eval" / n) for n in
                    ("train.jsonl", "test.jsonl", "ability-test.jsonl")},
    "penanda_sha256": sha(ROOT / "presets/penanda.json"),
}
(OUT / "blade_meta.json").write_text(json.dumps(results, indent=2) + "\n")
(ROOT / "out" / "results.json").write_text(json.dumps(results, indent=2) + "\n")
print(json.dumps(results, indent=2), flush=True)

zip_path = ROOT / "out" / "qinboss-blade-qwen2.5-0.5b.zip"
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUT.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(OUT.parent))
print(f"zip {zip_path} bytes={zip_path.stat().st_size} sha256={sha(zip_path)}", flush=True)
for f in sorted(OUT.iterdir()):
    print(f"file {f.name} bytes={f.stat().st_size} sha256={sha(f)}", flush=True)
