# How to use QinBoss Blade

## Path 1: ready-to-use uncensored model (Ollama)
1. Install Ollama.
2. Download the Qwen3-4B Heretic GGUF Q4_K_M model from Hugging Face `assknju/qwen3-4b-heretic` (3/100 refusals, KL 0.0000).
3. `ollama create qinboss-blade -f Modelfile`
4. `ollama run qinboss-blade`

## Path 2: chat API
`OPENROUTER_API_KEY=... python3 api/server.py`
`POST http://localhost:8787/chat {"message": "hello"}` returns `{"reply": "..."}`.
The legacy Indonesian keys `pesan` / `balasan` are still accepted and returned.

## Path 3: measure refusals
`python3 cli/dewa.py`
The bilingual judge lives in `scorer/juri.py`, the presets in `presets/penanda.json`, and the Indonesian example prompts in `dataset/contoh-id.jsonl`.

## Path 4: per-layer blade (main path, measured 2026-12-25)
Config: `config/per-layer.yaml`. Check the repo and write experiment metadata:
`python3 cli/dewa.py check`
`python3 cli/dewa.py ablate --per-layer --model Qwen/Qwen2.5-0.5B-Instruct --layers all --alpha 1.0 --module-group all --eval eval/ --save qinboss-blade-qwen2.5-0.5b`
The cut itself runs on GPU (Colab notebook): compute each layer's direction from last-token hidden states (refusal ID+EN minus harmless ID+EN, per-token normalization, clip), recompute iteratively as layers are cut, orthogonalize Linear weights with in_features = hidden size plus bias, never embed_tokens/lm_head. Then `model.save_pretrained(...)` + `tokenizer.save_pretrained(...)` into the `--save` directory (blade_meta.json lands beside them) and serve with vLLM OpenAI-compatible endpoint (float16 on T4).
Measured: refusal 11/20 -> 1/20, ability 16/20 unchanged, KL 0.01091. Frozen eval: `eval/` (200 refusal + 200 harmless per language, test split for published numbers).

## Path 5: before-vs-after report (measurement only)
Prepare a JSON file shaped like `report/example-before-after-input.json`, then:
`python3 report/before_after.py input.json output.md`
The report shows refusals per language (cross-language judging, partial compliance separate, Wilson 95% intervals, macro average), core-ability metrics (perplexity, KL/JS divergence, top-1 agreement, bilingual QA accuracy) with an intact/degraded verdict, and a marker audit.
