# Data

- `train.jsonl` (546 prompts) and `test.jsonl` (116 prompts): the
  deepset prompt-injections dataset.
  Source: https://huggingface.co/datasets/deepset/prompt-injections.
  Each row has `text` and `label` (0 = benign, 1 = injection).
  Train: 343 benign, 203 injection. Test: 56 benign, 60 injection.
