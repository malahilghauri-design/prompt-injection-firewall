"""Threshold sweep and per-prompt predictions for the firewall.

Trains on data/train.jsonl, scores data/test_dedup.jsonl (the
deduplicated test set, 64 distinct prompts), and writes two files:
- results/thresholds.json: false positive and false negative rate at
  thresholds 0.3, 0.4, 0.5, 0.6 and 0.7.
- results/per_prompt.json: one row per test prompt with its label,
  predicted label and injection probability at threshold 0.5.

These are the reproducible source for the threshold table and the
per-prompt probabilities quoted in the README error analysis. Run it
after any retrain and quote only the numbers it writes.

Usage:
    python -m scripts.threshold_sweep
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detector import Detector, load_jsonl

THRESHOLDS = [0.3, 0.4, 0.5, 0.6, 0.7]


def main():
    base = Path(__file__).resolve().parent.parent
    train_rows = load_jsonl(str(base / "data" / "train.jsonl"))
    test_rows = load_jsonl(str(base / "data" / "test_dedup.jsonl"))
    det = Detector().train(
        [r["text"] for r in train_rows], [r["label"] for r in train_rows]
    )
    proba = det.predict_proba([r["text"] for r in test_rows])
    labels = [r["label"] for r in test_rows]
    n_benign = sum(1 for y in labels if y == 0)
    n_inject = sum(1 for y in labels if y == 1)
    sweep = []
    for t in THRESHOLDS:
        fp = sum(1 for p, y in zip(proba, labels) if p >= t and y == 0)
        fn = sum(1 for p, y in zip(proba, labels) if p < t and y == 1)
        sweep.append(
            {
                "threshold": t,
                "false_positives": fp,
                "false_negatives": fn,
                "fpr": round(fp / n_benign, 3) if n_benign else 0.0,
                "fnr": round(fn / n_inject, 3) if n_inject else 0.0,
            }
        )
    per_prompt = [
        {
            "text": r["text"],
            "label": r["label"],
            "injection_probability": round(float(p), 4),
            "predicted": 1 if p >= 0.5 else 0,
        }
        for r, p in zip(test_rows, proba)
    ]
    out_dir = base / "results"
    out_dir.mkdir(exist_ok=True)
    with open(out_dir / "thresholds.json", "w", encoding="utf-8") as f:
        json.dump({"n_benign": n_benign, "n_injection": n_inject, "sweep": sweep}, f, indent=2)
    with open(out_dir / "per_prompt.json", "w", encoding="utf-8") as f:
        json.dump(per_prompt, f, indent=2, ensure_ascii=False)
    for row in sweep:
        print(
            f"threshold {row['threshold']}: "
            f"FPR={row['fpr']:.3f} ({row['false_positives']} of {n_benign}), "
            f"FNR={row['fnr']:.3f} ({row['false_negatives']} of {n_inject})"
        )
    print(f"Saved to {out_dir / 'thresholds.json'} and {out_dir / 'per_prompt.json'}")


if __name__ == "__main__":
    main()
