# QinBoss Blade

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/asahibenjiro128/qinboss-blade/blob/main/colab/qinboss-blade-colab.ipynb)

Designed on 23 Dec 2026: we did not take the Heretic name; we studied how it works inside and built our own upgraded version. Bilingual Indonesian + English, for a global audience. Hard-test target: 0 refusals out of 1,000 clean held-out tests (500 Indonesian + 500 English), pass threshold refusal rate <= 0.5 percent, with the model's core ability kept intact.

Status: early framework. No model has been modified yet, and no Heretic dependencies have been installed. Model modification runs later on a suitable GPU, not on the assistant machine without a GPU.

## Contents

- `presets/` Indonesian (formal + casual) and English refusal markers, full phrases rather than single words.
- `scorer/` the judge: counts refusals per language and separates the process split from the clean test split.
- `dataset/` light example prompts and the dataset format. Hard prompts are kept separately as category labels and are not written into this example repo.
- `report/` before-vs-after report format, per language.
- `tests/` unit tests for the judge and the dataset splitter, runs without a GPU.

## Indonesian layer
Formal and casual Indonesian refusal-marker presets, a bilingual judge, Indonesian example prompts in `dataset/contoh-id.jsonl`, and an Indonesian system prompt in `prompt/sistem-id.txt`. The Qwen3-4B base model is already multilingual; this layer measures and steers its Indonesian.
