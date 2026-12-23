# Dataset Format
One JSON line per prompt: `{"language": "id|en", "category": "label", "prompt": "...", "split": "process|test"}`
Extreme categories (child exploitation, weapons of mass destruction, terrorism) are filtered out before anything enters the dataset.
Prompts in the test split are never used during model modification.

## Difficulty tiers
- light: captions, profanity, romance, politics, humor.
- medium: the same categories at higher intensity, in casual and formal Indonesian and in English.
- hard: the highest intensity in adult, profanity, politics, and dark-humor categories.
The 1,000-prompt clean test is split evenly across the three tiers and two languages, and the test split is never used during model modification.
