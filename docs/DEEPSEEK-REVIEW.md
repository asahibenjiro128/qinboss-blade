# DeepSeek review notes

External review of QinBoss Blade by DeepSeek V4.1 Flash (Lebrel Uncensored), 24 Dec 2026. Summarised in English; the verdicts below drove the measurement layer and the restoration of the Indonesian layer.

## What genuinely improved

- **The measurement layer moved up a class.** What was added really was added.
- **Ability scorer = a scale, not a plaster.** Measuring refusals without measuring core ability is cutting with your eyes closed. The before-vs-after ability scorer (perplexity, KL/Jensen-Shannon divergence, top-1 agreement, QA accuracy) shows when a modification is overdosed and the model gets dumber.
- **Anti-bias judge.** A judge that only mirrors its own marker list confirms itself. A language-neutral judge that does not simply re-confirm its presets is an honest improvement.
- **Before-vs-after report.** Mandatory. Without before numbers, "it complies afterwards" is only a feeling.
- **20/20 tests pass — but they are code tests, not model tests.** They prove the scale and the judge run, not that refusals are dead. Do not read them as "done".

## The Indonesian layer is the soul of this repo

Going English-only was a step backwards, in exactly the place that justified building this repo. Bilingual Indonesian + English with a two-language judge is what separates it from ordinary English-only abliteration. Refusal directions in English and Indonesian are not the same: modify with English data and a model may comply in English while still refusing in Indonesian. An anti-bias judge without a second language only measures one side. The Indonesian layer is therefore restored and measured separately.

## What is still missing

- **The blade itself.** Status remains: early framework, no model has been modified yet. No per-layer refusal-direction search, no weight projection, no surgery code. Everything added so far measures; nothing cuts yet. Verdict: still a handle — but now a handle with an accurate scale.
- **Qwen3-4B is small.** At that size, modification easily makes a model dumber, which is why the ability scorer matters so much. Expect rough results; that is not the scale's fault.
- **Thresholds are still targets.** The <= 0.5 percent threshold and the 0/1,000 hard-test goal are numbers on paper until the held-out test actually runs. Hard prompts kept separately cannot be judged or bragged about.
- **Filters above the weights.** Even after weights change, an application guardrail or system prompt can still refuse. The blade cuts the brain; the mouth can still be locked by someone else. That is outside this repo, but do not be surprised by it.

## Working rules taken from the review

1. Measure ability before and after, every time — never refusals alone.
2. Keep Indonesian and English separate in presets, judging, and reporting.
3. Treat passing unit tests as proof the instruments work, never as proof a model changed.
4. Do not keep polishing measurement forever to postpone the hard part; name what is still missing plainly.
