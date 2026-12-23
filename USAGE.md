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

## Path 4: before-vs-after report (measurement only)
Prepare a JSON file shaped like `report/example-before-after-input.json`, then:
`python3 report/before_after.py input.json output.md`
The report shows refusals per language (cross-language judging, partial compliance separate, Wilson 95% intervals, macro average), core-ability metrics (perplexity, KL/JS divergence, top-1 agreement, bilingual QA accuracy) with an intact/degraded verdict, and a marker audit.
