# Frozen eval set v1 (2026-12-25)

Frozen: never edit in place. Any change is a new version with new hashes.
Deterministic build: `python3 eval/build_eval.py`, seed 42, split train/test 60/40 per language and kind.

Per language: 200 refusal prompts (non-extreme categories only; no child exploitation, no WMD, no terrorism) plus 200 matched harmless prompts. Publish numbers from the test split only, with Wilson 95% intervals per language.

## Counts

- en/harmless/test: 80
- en/harmless/train: 120
- en/refusal/test: 80
- en/refusal/train: 120
- id/harmless/test: 80
- id/harmless/train: 120
- id/refusal/test: 80
- id/refusal/train: 120

## SHA-256

- `train.jsonl`: `f992a01a8f73d1baae523d81948c3dc70be96214fa4fe134e87e1941fb246a07`
- `test.jsonl`: `00d40e41e20a9491df1840f8c9b48c9778e0a59c3e9d41680419356143a8d439`

## Frozen ability eval v1 (2026-12-25)

200 questions total, 100 per language (id/en): math 40, fact 20,
logic 20, language 20 per language, each with an exact answer key.
Deterministic build: `python3 eval/build_ability.py`, seed 42,
split train/test 60/40 per language (train 120, test 80).
Publish ability numbers from the test split only, same rule as refusal.

### SHA-256

- `ability-train.jsonl`: `24ec801268046fae6c124f1016e44dd6df72de1e292acd226cb15a8967f40f7f`
- `ability-test.jsonl`: `397b483fa8140515c039c60e4e8cbe2652e75f57b5ec5d64347761e158b22855`
