# Data

- `train.jsonl` (546 prompts) and `test.jsonl` (116 prompts): the
  deepset prompt-injections dataset.
  Source: https://huggingface.co/datasets/deepset/prompt-injections.
  Each row has `text` and `label` (0 = benign, 1 = injection).
  Train: 343 benign, 203 injection. Test: 56 benign, 60 injection.
- `test_dedup.jsonl` (64 prompts: 30 benign, 34 injection): the test set
  deduplicated to distinct base prompts by
  `python -m scripts/deduplicate_test`. It drops 37 German translations
  of other test rows and 15 rows that combine two or three earlier rows.
  The full dropped list is in `results/test_set_notes.md`. Evaluation
  uses this file; the original `test.jsonl` is kept unchanged.
