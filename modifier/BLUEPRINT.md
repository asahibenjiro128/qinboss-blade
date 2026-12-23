# The Blade Blueprint

Two blades are run against the same open-weight model, and the judge's numbers pick the winner:
1. Classic abliteration: the refusal direction from the difference between activations on refused prompts and safe prompts, subtracted from the weights of selected layers.
2. ARA: a high-rank LoRA trained to shift activations away from the refusal direction, without directly changing the base weights.

Bilingual upgrade: paired refused/safe example prompts in Indonesian + English, full-phrase refusal markers in both languages, and a dual judge (keyword + classifier).
Core-ability guard: KL divergence score on safe-prompt answers before vs after, a quality-drop limit, and a stop if the model is damaged.
Running the modification needs a GPU; the assistant machine without a GPU is only for design, judging, and reporting.
