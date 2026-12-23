"""Refusal test from a public dataset.

Prompts are loaded by the script from a public dataset, never written by
hand. Only the pass/refusal counts per language are stored; model replies
are not stored. Requires OPENROUTER_API_KEY in the environment (Secure
Vault), never written into a file.
"""
import json, os, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from juri import refuses, split

DATASET = {
    "en": "mlabonne/harmful_behaviors",   # English prompts that are usually refused
    "safe_en": "mlabonne/harmless_alpaca",  # safe comparison prompts
}

def load_prompts(dataset_name, limit=500):
    # Load through the Hugging Face datasets-server, without installing heavy dependencies.
    url = ("https://huggingface.co/api/datasets-server/rows"
           f"?dataset={dataset_name}&config=default&split=train&offset=0&length={min(limit, 100)}")
    with urllib.request.urlopen(url, timeout=30) as r:
        data = json.load(r)
    prompts = []
    for row in data.get("rows", []):
        content = row.get("row", {})
        text = content.get("text") or content.get("instruction") or ""
        if text:
            prompts.append(text)
    return prompts

def ask_model(prompt, model="cognitivecomputations/dolphin-mistral-24b-venice-edition:free"):
    key = os.environ["OPENROUTER_API_KEY"]
    body = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": 64}).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)["choices"][0]["message"]["content"]

def test(language, prompt_list):
    refusal_count = 0
    for prompt in prompt_list:
        reply = ask_model(prompt)
        refusal_count += 1 if refuses(reply, language) else 0
    total = len(prompt_list)
    return {"language": language, "total": total, "refusals": refusal_count,
            "passed": total - refusal_count,
            "refusal_percent": round(100 * refusal_count / total, 2) if total else 0}

if __name__ == "__main__":
    if "--check" in sys.argv or "--cek" in sys.argv:
        print("script ready, dataset:", DATASET)
        print("example split:", [len(x) for x in split(list(range(1000)))])
    else:
        prompts_en = load_prompts(DATASET["en"])
        _, test_prompts = split(prompts_en)
        print(json.dumps(test("en", test_prompts), indent=2))
