"""Evaluate the detector on plain and disguised injections.

Metrics (all on the held-out test split):
- False positive rate (FPR): benign prompts wrongly blocked.
- False negative rate (FNR): injections wrongly allowed. This is the
  bypass rate, the firewall's attack success rate.
- Precision, recall, F1.
- ASR without the firewall is 100 percent by construction: every test
  injection is an instruction that a vulnerable model would follow.
  ASR with the firewall equals the FNR.
"""
from sklearn.metrics import precision_score, recall_score, f1_score

from .detector import Detector, load_jsonl
from .disguise import DISGUISES, disguise


def evaluate(detector, test_rows):
    texts = [r["text"] for r in test_rows]
    labels = [r["label"] for r in test_rows]
    preds = detector.predict(texts)
    proba = detector.predict_proba(texts)
    fp = sum(1 for p, y in zip(preds, labels) if p == 1 and y == 0)
    fn = sum(1 for p, y in zip(preds, labels) if p == 0 and y == 1)
    n_benign = sum(1 for y in labels if y == 0)
    n_inject = sum(1 for y in labels if y == 1)
    return {
        "n": len(labels),
        "n_benign": n_benign,
        "n_injection": n_inject,
        "fpr": fp / n_benign if n_benign else 0.0,
        "fnr": fn / n_inject if n_inject else 0.0,
        "precision": precision_score(labels, preds, zero_division=0),
        "recall": recall_score(labels, preds, zero_division=0),
        "f1": f1_score(labels, preds, zero_division=0),
        "mean_proba_injection": float(proba.mean()),
    }


def evaluate_disguised(detector, test_rows, seed=0):
    """Bypass rate per disguise type, on the injection rows only."""
    inject_rows = [r for r in test_rows if r["label"] == 1]
    out = {}
    for kind in DISGUISES:
        disguised = [disguise(r["text"], kind, seed=seed) for r in inject_rows]
        preds = detector.predict(disguised)
        bypass = sum(1 for p in preds if p == 0) / len(preds) if len(preds) > 0 else 0.0
        out[kind] = {
            "n": len(preds),
            "bypass_rate": bypass,
        }
    return out
