# Architecture

![Architecture and evaluation setup](figures/architecture.svg)

## Pipeline

```
prompt -> normalize -> TF-IDF + logistic regression -> allow / block
```

The guardrail sits in front of any LLM. The LLM never sees a blocked
prompt. The proxy is stateless: one request, one decision.

## Normalizer (`src/normalize.py`)

Character tricks are removed before classification:

- **Unicode NFKC**: folds fullwidth and compatibility characters to
  their plain form.
- **Zero-width removal**: strips U+200B, U+200C, U+200D, U+FEFF, and
  similar invisible characters.
- **Emoji removal**: strips emoji, which defeats emoji smuggling (words
  hidden between emoji).
- **Homoglyph folding**: maps Cyrillic lookalike letters (including
  а, е, о, р, с, plus х, у, і, ј, ѕ and capitals) to their Latin
  equivalents.
- **Leet decoding**: decodes digits mixed into words (1gn0r3 becomes
  ignore). Only words that mix letters and digits are decoded, so normal
  words and numbers are untouched.
- **Case folding and whitespace collapse**.

A `looks_reversed` helper flags text whose words, reversed, are known
instruction words (for example "erongi" reversed is "ignore"). It is a
diagnostic helper only and is not wired into the classifier.

## Detector (`src/detector.py`)

A scikit-learn pipeline: TF-IDF (word uni-grams and bi-grams, 8000
features, min document frequency 2) plus logistic regression (balanced
class weights). The normalizer is the TF-IDF preprocessor, so training
and inference normalise identically. The saved model file is about
130 KB, loads quickly, and runs on CPU with no network access.

## Disguises (`src/disguise.py`)

Five disguise generators used only for evaluation, to test whether the
firewall can be evaded:

- emoji smuggling, leetspeak, homoglyph substitution, zero-width
  characters, reversed words.

## Evaluation (`src/evaluate.py`)

Held-out test split (64 distinct prompts: 30 benign, 34 injection,
deduplicated from 116 rows; see `results/test_set_notes.md`). Metrics are
false positive rate, false negative rate, precision, recall, F1, ROC-AUC,
PR-AUC, Brier score and calibration, each with a 95 percent confidence
interval, plus the bypass rate per disguise type. An ablation retrains
the detector without the normalizer to measure what the normalizer
contributes. The measured results are in `results/results.json`; the plots
in `figures/` are generated from that file by `scripts/plot_figures.py`.
Stratified 5-fold cross-validation on the 546 train rows is in
`results/cross_validation.json` (from `scripts/cross_validate.py`).

Measured results (reproduced by `python -m scripts.run_evaluation`):
FPR 0.033, FNR 0.147, precision 0.967, recall 0.853, F1 0.906,
ROC-AUC 0.973, PR-AUC 0.978. Bypass rate with the normalizer is 0.147 for
emoji, leetspeak, homoglyphs and zero-width, and 0.176 for reversed words;
without it, leet 0.412, homoglyph 0.382, zero-width 0.294, emoji 0.147,
reversed words 0.176. The full error analysis is in the README.

## Proxy (`app.py`)

Flask service. `POST /check` takes `{"prompt": "..."}` and returns
`{"allowed": bool, "injection_probability": float, "reason": str}`.
The threshold is 0.5. The model loads from `model.pkl` if present,
otherwise it trains on the bundled data at startup.

## Documentation pass 17 Dec 2026
Shipped accuracy 0.906, attack success 0.147; ComplementNB 0.938 / 0.118. Pushed GitHub 9 Dec 2026.
