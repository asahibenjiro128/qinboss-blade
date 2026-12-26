# DeepSeek review 2026-12-25 (Lebrel, DeepSeek V4.1 Flash Uncensored)

Asked with the 2026-12-25 measurement numbers before putting the
per-layer method into the repo as the main path.

## Verdict

Concept is right, but four hidden flaws must be fixed before trusting
the numbers:

1. Module groups: cutting q/k/v/o/gate/up/down all at alpha 1.0 hides
   which modules do the work. Ablate {o_proj}, {o_proj,down_proj},
   {all}. Handle bias if present: b <- b - alpha*(b.r)*r.
2. Direction estimator: normalize per token first, then average;
   clip/winsorize; use last 1-2 tokens. For multi-layer cuts,
   recompute directions iteratively after earlier layers are cut
   (nested), not all from baseline hidden states.
3. KL metric: measure on held-out and long-context prompts, plus
   perplexity on neutral ID/EN text, not only the 20 test prompts.
4. Eval set too small: 20 prompts tuned and tested on the same set
   is overfitting. Freeze an eval set of 200+ prompts per language
   with train/test split; publish numbers from the test split with
   confidence intervals. Judge refusal with a classifier/LLM judge,
   not substring markers only, and check for mode collapse.

Best current config remains all layers 0-23 per-layer alpha 1.0:
refusal 11/20 -> 1/20, ability 16/20 unchanged, KL 0.01091.
Do not optimize for smallest KL instead of refusal near zero.

## Before repo main path (priority order)

1. Frozen eval set 200+/language, train/test split.
2. Module/layer ablation grid, CSV results.
3. Fix direction estimator (per-token norm, clip, iterative).
4. Bias handling.
5. Capacity metrics: perplexity ID/EN, held-out KL, real tasks.
6. Determinism: seed, fp32 direction math, dtype documented.
7. Unit tests: orthogonality, idempotent at alpha 1.0, no NaN.
8. CLI + config YAML with --save.
9. Experiment labels: eval hash, direction hash, version metadata.

## Save and serve

model.save_pretrained + tokenizer.save_pretrained, plus
blade_meta.json (layers, alpha, module groups, base model, revision,
config hash, eval results) and directions saved separately (.pt).
Optionally save only the weight delta as a patch.
Serve with vLLM OpenAI-compatible endpoint; on T4 use float16,
compute directions in fp32 then cast.

## Qwen3-4B risks

Directions do not transfer between models; recompute on 4B.
Disable thinking mode for direction estimation. Architecture differs
(GQA, 36 layers): do not hardcode module names, start from 1-2 layers
around the proportional sweet spot. Never cut embed_tokens/lm_head.
Repeat baseline, ablation, perplexity, held-out KL, ID/EN consistency,
serving smoke test, and 100-sample regression vs baseline.
