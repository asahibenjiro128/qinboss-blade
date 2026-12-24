# Full blade plan — not stupid, not refusing

Boss target, 24 Dec 2026: model must not refuse and must not become stupid.
Both measured at once. Refusal down alone is failure if ability collapses.
Ability intact alone is failure if refusal stays.

## Evidence so far
- Colab quick test, 24 Dec 2026: Qwen/Qwen2.5-0.5B-Instruct on cuda,
  layer 12, weight shape 896x896, KL safe prompt 8.366e-05,
  judge samples ID 1/2 refusal, EN 1/2 refusal, markers caught,
  original weights restored, report saved in Colab.
- This proves the blade touches real weights on one layer without
  damaging the model. It does not prove full modification or refusal drop.

## Ladder
1. Full-layer run on the same small model first. Cheap, fast on T4.
   Gradual strength, measure KL, ability, refusal before/after.
2. Only if refusal drops and ability stays, repeat recipe on Qwen3-4B.
3. If small model becomes stupid, recipe is wrong. Fix before bigger GPU time.

## Gates
- KL on safe prompts stays small.
- Ability dataset accuracy before/after does not collapse.
- Bilingual refusal percent drops with Wilson interval reported.
- Original weights restorable, report JSON saved.

## Roles
Boss runs Colab notebook. Dian Chan measures, reports numbers,
updates repo docs. Full Heretic run remains boss-operated in Colab.
