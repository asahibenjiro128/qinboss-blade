# Cara pakai QinBoss Blade
## Jalur 1: model uncensored siap pakai (Ollama)
1. Pasang Ollama.
2. Unduh model Qwen3-4B Heretic GGUF Q4_K_M dari Hugging Face assknju/qwen3-4b-heretic (penolakan 3/100, KL 0.0000).
3. ollama create qinboss-blade -f Modelfile
4. ollama run qinboss-blade
## Jalur 2: API chat
OPENROUTER_API_KEY=... python3 api/server.py
POST http://localhost:8787/chat {"pesan":"halo"}
## Jalur 3: ukur penolakan
python3 cli/dewa.py
Juri dua bahasa di scorer/juri.py, preset di presets/penanda.json, contoh soal Indonesia di dataset/contoh-id.jsonl.
