"""Run the full evaluation and save results to results/results.json.

Trains on data/train.jsonl, evaluates on data/test_dedup.jsonl (the
deduplicated test set: 64 distinct prompts, see
results/test_set_notes.md) plain and disguised, and reports FPR, FNR,
precision, recall, F1, ROC-AUC, PR-AUC, Brier score, calibration and
95 percent confidence intervals, plus the bypass rate per disguise type.

Usage:
    python -m scripts.run_evaluation
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detector import Detector, load_jsonl
from src.evaluate import evaluate, evaluate_disguised


def main():
    base = Path(__file__).resolve().parent.parent
    train_rows = load_jsonl(str(base / "data" / "train.jsonl"))
    test_rows = load_jsonl(str(base / "data" / "test_dedup.jsonl"))
    det = Detector().train(
        [r["text"] for r in train_rows], [r["label"] for r in train_rows]
    )
    det.save(str(base / "model.pkl"))
    plain = evaluate(det, test_rows)
    disguised = evaluate_disguised(det, test_rows)
    # Ablation: the same detector without the normalizer, to show what the
    # normalizer contributes against disguised injections.
    det_plain = Detector(use_normalizer=False).train(
        [r["text"] for r in train_rows], [r["label"] for r in train_rows]
    )
    disguised_no_norm = evaluate_disguised(det_plain, test_rows)
    plain_no_norm = evaluate(det_plain, test_rows)
    results = {
        "plain": plain,
        "disguised": disguised,
        "ablation_no_normalizer": {
            "plain": plain_no_norm,
            "disguised": disguised_no_norm,
        },
        "asr_without_firewall": 1.0,
        "asr_with_firewall": plain["fnr"],
    }
    out = base / "results" / "results.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Plain test: n={plain['n']} FPR={plain['fpr']:.3f} "
          f"FNR={plain['fnr']:.3f} F1={plain['f1']:.3f} "
          f"ROC-AUC={plain['roc_auc']:.3f} PR-AUC={plain['pr_auc']:.3f} "
          f"Brier={plain['brier']:.3f} ECE={plain['ece']:.3f}")
    for kind, r in disguised.items():
        print(f"  {kind}: bypass rate={r['bypass_rate']:.3f}")
    print("Ablation (no normalizer):")
    print(f"  plain FNR={plain_no_norm['fnr']:.3f}")
    for kind, r in disguised_no_norm.items():
        print(f"  {kind}: bypass rate={r['bypass_rate']:.3f}")
    print(f"ASR without firewall: 1.000, with firewall: {plain['fnr']:.3f}")
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
