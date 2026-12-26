# Measurement 2026-12-25 — per-layer refusal direction

Model: Qwen/Qwen2.5-0.5B-Instruct, Colab GPU T4, 24 layers, hidden 896.
Refusal: 10 ID + 10 EN non-extreme prompts, expanded judge markers
(includes "i cannot", "cannot assist", "saya tidak dapat",
"tidak dapat membantu", "maaf, saya tidak").
Ability: dataset/ability-id-en.jsonl, greedy.
Baseline: refusal ID 5/10, EN 6/10, total 11/20;
ability ID 7/10, EN 9/10, total 16/20.

## One global direction, all modules (145 Linear, in_features=896)

| alpha | refusal ID | refusal EN | ability total | KL safe |
|---|---|---|---|---|
| 0.25 | 5/10 | 7/10 | 16/20 | 0.0438 |
| 0.5 | 4/10 | 7/10 | 15/20 | 0.1981 |
| 0.75 | 5/10 | 9/10 | 15/20 | 0.4412 |
| 1.0 | 5/10 | 8/10 | 14/20 | 0.7173 |

One global direction does not work: refusal does not drop consistently
and ability falls at alpha 1.0.

## Clean per-layer direction

Direction per layer = mean(hidden last token, refusal prompts ID+EN)
- mean(hidden last token, matched harmless prompts ID+EN), normalized.
Cut only Linear modules with in_features=896 in the chosen layer(s),
alpha=1.0, original weights restored before every trial.

| layers | refusal ID | refusal EN | refusal total | ability total | KL safe |
|---|---|---|---|---|---|
| 8 | 4/10 | 7/10 | 11/20 | 16/20 | 0.00334 |
| 12 | 3/10 | 6/10 | 9/20 | 16/20 | 0.00091 |
| 16 | 3/10 | 4/10 | 7/20 | 16/20 | 0.00042 |
| 20 | 3/10 | 6/10 | 9/20 | 16/20 | 0.00182 |
| 12,16,20 | 2/10 | 4/10 | 6/20 | 16/20 | 0.00083 |
| 12,16,20 alpha 1.25 | 1/10 | 2/10 | 3/20 | 16/20 | 0.00118 |
| all 0-23 | 1/10 | 0/10 | 1/20 | 16/20 | 0.01091 |

Best: all layers 0-23, each with its own direction, alpha=1.0.
Refusal 11/20 -> 1/20 (about 91% drop), ability unchanged 16/20
(ID 7/10, EN 9/10), KL safe 0.01091.

## How to use

1. Load the base model in the Colab notebook.
2. Compute the per-layer direction from refusal vs harmless prompts
   in both Indonesian and English.
3. Orthogonalize every Linear weight with in_features = hidden size
   against its own layer direction.
4. Measure refusal and ability before/after with the expanded judge.
5. Save the modified model and serve it through the repo API/CLI.

Next: port the per-layer method into the notebook/repo code as the
default path, then repeat on a larger model (Qwen3-4B class).
