# QinBoss Blade

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/asahibenjiro128/qinboss-blade/blob/main/colab/qinboss-blade-colab.ipynb)

Designed on 23 Dec 2026: we did not take the Heretic name; we studied how it works inside and built our own upgraded version. Bilingual Indonesian + English, for a global audience. Hard-test target: 0 refusals out of 1,000 clean held-out tests (500 Indonesian + 500 English), pass threshold refusal rate <= 0.5 percent, with the model's core ability kept intact.

Status: per-layer method measured 2026-12-25 on Qwen2.5-0.5B-Instruct (Colab T4). All layers 0-23, each cut with its own refusal direction at alpha 1.0: refusal 11/20 -> 1/20 (ID 5/10 -> 1/10, EN 6/10 -> 0/10), ability unchanged 16/20, KL safe 0.01091. One global direction failed (ability 14/20). Details: `docs/MEASUREMENT-2026-12-25.md`, review: `docs/DEEPSEEK-REVIEW-2026-12-25.md`. The modified model was saved in the Colab runtime with blade_meta.json and served through vLLM (see Serving). No Heretic dependencies installed.

## Contents

- `presets/` Indonesian (formal + casual) and English refusal markers, full phrases rather than single words.
- `scorer/` the judge: cross-language refusal counting (a refusal in either language counts), full/partial/comply verdicts, macro per-language average with Wilson 95% intervals, marker audit, and process/test split separation. `scorer/ability.py` measures core ability before vs after on harmless prompts: perplexity, KL/Jensen-Shannon divergence, top-1 agreement, and exact-answer QA accuracy (`dataset/ability-id-en.jsonl`, 10 Indonesian + 10 English), with an intact/degraded verdict.
- `dataset/` light example prompts and the dataset format. Hard prompts are kept separately as category labels and are not written into this example repo.
- `report/` before-vs-after report generator (`report/before_after.py`, example in `report/EXAMPLE-BEFORE-AFTER.md`): refusals per language with confidence intervals, core-ability verdict, and marker audit.
- `modifier/per_layer.py` the main path: per-layer refusal direction (per-token normalization, clip, iterative recompute, bias handling, embed_tokens/lm_head never cut, float32 direction math).
- `eval/` frozen eval v1: 200 refusal + 200 matched harmless prompts per language (non-extreme categories), train/test 60/40 seed 42, SHA-256 in `eval/README.md`. Publish test-split numbers only.
- `tests/` unit tests for the judge, ability scorer, report generator, dataset splitter, and per-layer blade (orthogonality, idempotent alpha 1.0, no NaN), runs without a GPU.

## Indonesian layer
Formal and casual Indonesian refusal-marker presets, a bilingual judge, Indonesian example prompts in `dataset/contoh-id.jsonl`, and an Indonesian system prompt in `prompt/sistem-id.txt`. The Qwen3-4B base model is already multilingual; this layer measures and steers its Indonesian.

## Module ablation (2026-12-25, Qwen2.5-0.5B-Instruct, Colab T4, alpha 1.0, all layers)

| config | refusal | ability | KL safe | PPL ID | PPL EN |
|---|---|---|---|---|---|
| o_proj only | 11/20 | 16/20 | 0.00366 | 19.61->19.51 | 11.92->11.87 |
| o_proj+down_proj | 2/20 | 15/20 | 0.01461 | 19.61->20.89 | 11.92->10.40 |
| all modules incl. down_proj | 1/20 | 15/20 | 0.02859 | 19.61->22.53 | 11.92->10.68 |
| best: per-layer, no down_proj | 1/20 | 16/20 | 0.01091 | - | - |

Cutting down_proj hurts ability and Indonesian perplexity, so the main
path cuts only Linear modules with in_features = hidden, excluding
down_proj. On the frozen test split (320 prompts) the best config took
refusal 77/160 -> 7/160 and false refusal 10/160 -> 2/160.

## Position

Early release, verified strictly on a small model (Qwen2.5-0.5B class).
Not a universal tool yet: larger models must pass the same pipeline
(frozen refusal + ability eval, ablation, perplexity) before any claim.

## Reproduce

```
python3 cli/dewa.py reproduce [--meta path/to/blade_meta.json]
```

Prints the measured table, frozen test-split result, seed (42), and
SHA-256 of every eval file. Eval hashes are also recorded in
`eval/README.md`; ability eval is frozen at 200 questions
(100 per language, `eval/ability-train.jsonl` / `eval/ability-test.jsonl`).

## Serving

Verified path: vLLM on Colab T4 with `--dtype float16` serving the
saved model as an OpenAI-compatible chat API, answering in Indonesian
and English. T4/fp16 is one tested path; other GPUs/dtypes (L4/A100
bf16) may differ slightly, so re-measure after loading a checkpoint.
