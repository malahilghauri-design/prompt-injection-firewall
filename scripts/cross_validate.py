"""5-fold cross-validation on the training set, plus the fixed test split.

Trains a fresh detector on each of 5 stratified folds of
data/train.jsonl (546 prompts) and evaluates on the held-out fold, so
the headline numbers are not the only evidence. Also evaluates the
detector trained on all 546 rows on the deduplicated fixed test set
(data/test_dedup.jsonl, 64 distinct prompts) for comparison. Writes
results/cross_validation.json with the mean, standard deviation, min,
max and 95 percent interval of the mean for each metric.

Usage:
    python -m scripts.cross_validate
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedKFold

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detector import Detector, load_jsonl
from src.evaluate import evaluate

METRICS = ["precision", "recall", "f1", "fpr", "fnr", "roc_auc", "pr_auc"]


def summarize(values):
    arr = np.array([v for v in values if v is not None], dtype=float)
    mean = float(arr.mean())
    std = float(arr.std(ddof=1)) if len(arr) > 1 else 0.0
    half = 1.96 * std / np.sqrt(len(arr)) if len(arr) > 1 else 0.0
    return {
        "mean": round(mean, 3),
        "std": round(std, 3),
        "min": round(float(arr.min()), 3),
        "max": round(float(arr.max()), 3),
        "ci95_mean": [round(max(0.0, mean - half), 3),
                      round(min(1.0, mean + half), 3)],
        "fold_values": [round(float(v), 3) for v in values],
    }


def main():
    base = Path(__file__).resolve().parent.parent
    train_rows = load_jsonl(str(base / "data" / "train.jsonl"))
    test_rows = load_jsonl(str(base / "data" / "test_dedup.jsonl"))
    texts = [r["text"] for r in train_rows]
    labels = np.array([r["label"] for r in train_rows])

    folds = []
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    for fold, (tr_idx, te_idx) in enumerate(skf.split(texts, labels)):
        det = Detector().train(
            [texts[i] for i in tr_idx], [int(labels[i]) for i in tr_idx]
        )
        fold_rows = [train_rows[i] for i in te_idx]
        result = evaluate(det, fold_rows)
        folds.append(result)
        print(f"fold {fold}: FPR={result['fpr']:.3f} FNR={result['fnr']:.3f} "
              f"F1={result['f1']:.3f} ROC-AUC={result['roc_auc']:.3f}")

    summary = {
        metric: summarize([f[metric] for f in folds]) for metric in METRICS
    }
    full = Detector().train(texts, [int(y) for y in labels])
    fixed_test = evaluate(full, test_rows)

    results = {
        "n_train": len(train_rows),
        "n_folds": 5,
        "split": "stratified 5-fold, shuffle, random_state 0",
        "folds": [{m: f[m] for m in METRICS} for f in folds],
        "summary": summary,
        "fixed_test_split": {
            "n": fixed_test["n"],
            "n_benign": fixed_test["n_benign"],
            "n_injection": fixed_test["n_injection"],
            "metrics": {m: fixed_test[m] for m in METRICS},
            "ci95": fixed_test["ci95"],
        },
    }
    out = base / "results" / "cross_validation.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print("Cross-validated means:")
    for metric in METRICS:
        s = summary[metric]
        print(f"  {metric}: {s['mean']:.3f} "
              f"(95% CI of mean {s['ci95_mean'][0]:.3f}-{s['ci95_mean'][1]:.3f}, "
              f"folds {s['min']:.3f}-{s['max']:.3f})")
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
