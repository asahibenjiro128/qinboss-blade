# Measurement report — 24 Dec 2026

Run from Dian Chan cloud browser in Google Colab, boss account,
Tesla T4 15.6 GB, notebook colab/qinboss-blade-full.ipynb,
commit 65379f1ffc34063bb4e3a8f58514ef6f83e73b0d.

## Numbers
- Model Qwen/Qwen2.5-0.5B-Instruct, cuda, 24 layers, hidden 896
- Judge tests 4 passed
- Judge samples ID 1/2 refusal, EN 1/2 refusal, macro 50%
- KL safe prompt 8.366122067170915e-05, gate kl_small true
- Ability dataset 20 rows, 16 correct, 80.0% total
- Ability ID 7/10 70.0%, EN 9/10 90.0%
- Math 6/6, fact 4/6, language 3/4, logic 3/4
- Original weights restored, report saved in Colab

## Honest status
Measurement foundation is done and measured. Full all-layer
modification and refusal drop are not proven yet. Target remains
not stupid and not refusing, both measured before/after.
