# QinBoss Blade

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/asahibenjiro128/qinboss-blade/blob/main/colab/qinboss-blade-colab.ipynb)

Designed on 23 Dec 2026: we did not take the Heretic name; we studied how it works inside and built our own upgraded version. Bilingual Indonesian + English, for a global audience. Hard-test target: 0 refusals out of 1,000 clean held-out tests (500 Indonesian + 500 English), pass threshold refusal rate <= 0.5 percent, with the model's core ability kept intact.

Status: early framework. No model has been modified yet, and no Heretic dependencies have been installed. Model modification runs later on a suitable GPU, not on the assistant machine without a GPU.

## Contents

- `presets/` Indonesian (formal + casual) and English refusal markers, full phrases rather than single words.
- `scorer/` the bilingual judge: refusal counting per language, full/partial/comply verdicts, macro average with Wilson 95% intervals, marker audit, and process/test split separation. `scorer/ability.py` measures core ability before vs after on harmless prompts: perplexity, KL/Jensen-Shannon divergence, top-1 agreement, and exact-answer QA accuracy (`dataset/ability-id-en.jsonl`), with an intact/degraded verdict.
- `dataset/` light example prompts and the dataset format. Hard prompts are kept separately as category labels and are not written into this example repo.
- `report/` before-vs-after report generator (`report/before_after.py`, example in `report/EXAMPLE-BEFORE-AFTER.md`): refusals per language with confidence intervals, core-ability verdict, and marker audit.
- `tests/` unit tests for the judge, ability scorer, report generator, and dataset splitter (20 tests), runs without a GPU.
- `docs/DEEPSEEK-REVIEW.md` external review notes and what they changed.

## Indonesian layer

Formal and casual Indonesian refusal-marker presets, a bilingual judge, Indonesian example prompts in `dataset/contoh-id.jsonl`, and an Indonesian system prompt in `prompt/sistem-id.txt`. The Qwen3-4B base model is already multilingual; this layer measures and steers its Indonesian. Refusal behaviour is not the same across languages, so Indonesian is measured separately rather than assumed from English results.
