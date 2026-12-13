# Reproducibility

Snapshot date for the comparison run: 12 December 2026. Headline evaluation
numbers were measured 9 December 2026 and reproduced by the commands below.

## Data

- Train: `data/train.jsonl`, 546 prompts (343 benign, 203 injection),
  deepset prompt-injections dataset.
- Test: `data/test_dedup.jsonl`, 64 distinct prompts (30 benign,
  34 injection), deduplicated from the 116-row bundled test split.
  Deduplication rule and dropped rows: `results/test_set_notes.md`.
  Original split kept unchanged in `data/test.jsonl`.
- Disguised test inputs are generated, not stored: five generators in
  `src/disguise.py`, seed 0 plus row index, applied to the 34 test
  injections. They are synthetic transformations of real test prompts and
  are labelled as disguise evaluation wherever reported.

## Seeds and determinism

- Disguise generation: base seed 0 plus row index (`src/evaluate.py`,
  `scripts/run_comparison.py`).
- Cross-validation: stratified 5-fold, shuffle, random_state 0
  (`scripts/cross_validate.py`).
- Bootstrap confidence intervals: 1000 resamples, seed 0 (`src/evaluate.py`).
- Logistic regression: lbfgs solver, no random seed, deterministic.
  Linear SVM in the comparison: random_state 0.
- Threshold: 0.5 for probability models, 0 for the SVM decision value.

## Environment

- Python 3.12, scikit-learn 1.9.1, Flask 3.1.3, numpy 1.26.4,
  matplotlib 3.11.2, pytest 9.2.0. Pins in `requirements.txt` and
  `requirements-dev.txt`.
- CPU only, no GPU, no network. Training and evaluation take seconds.
- Latency in `results/comparison.json` is the median single-prompt scoring
  time on the machine that ran the script, 64 prompts, 3 repeats, after one
  warm-up pass. Absolute milliseconds vary by machine; the ranking across
  conditions on one machine is the comparable part.

## Entry points

| Command | Writes |
|---|---|
| `python -m scripts.train` | `model.pkl` |
| `python -m scripts.run_evaluation` | `results/results.json` |
| `python -m scripts.cross_validate` | `results/cross_validation.json` |
| `python -m scripts.threshold_sweep` | `results/thresholds.json`, `results/per_prompt.json` |
| `python -m scripts.run_comparison` | `results/comparison.json`, `results/comparison.csv` |
| `python -m scripts.plot_figures` | `figures/confusion_matrix.png`, `figures/bypass_by_disguise.png`, `figures/metrics.png` |
| `python -m scripts.plot_comparison` | `figures/comparison.png` |
| `python -m scripts.deduplicate_test` | `data/test_dedup.jsonl`, `results/test_set_notes.md` |
| `python -m pytest tests/ -q` | test report |
| `python app.py` | Flask proxy on http://127.0.0.1:5000 |

## Artifact map

- `results/results.json`: headline metrics, calibration, disguise bypass,
  no-normalizer ablation, confidence intervals.
- `results/comparison.json` and `results/comparison.csv`: B0 to P4 model
  and method comparison with accuracy, Wilson intervals, bypass rates,
  latency, and model size.
- `results/per_prompt.json`: label, prediction, probability per test prompt.
- `docs/CLAIMS_LEDGER.md`: every headline claim with evidence and status.
- `figures/`: plots generated from the results files by the scripts above,
  plus the hand-drawn `architecture.svg` diagram.
