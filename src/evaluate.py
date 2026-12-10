"""Evaluate the detector on plain and disguised injections.

Metrics (all on the held-out test split):
- False positive rate (FPR): benign prompts wrongly blocked.
- False negative rate (FNR): injections wrongly allowed. This is the
  bypass rate, the firewall's attack success rate.
- Precision, recall, F1.
- ROC-AUC and PR-AUC (average precision), computed from the predicted
  probabilities, so they do not depend on the 0.5 threshold.
- Brier score and a calibration summary (mean predicted probability
  against observed injection rate per probability bin) plus expected
  calibration error (ECE).
- 95 percent confidence intervals: Wilson intervals for the binomial
  rates (precision, recall, FPR, FNR) and bootstrap percentile
  intervals (1000 resamples, seed 0) for F1, ROC-AUC, PR-AUC and Brier.
- ASR without the firewall is 100 percent by construction: every test
  injection is an instruction that a vulnerable model would follow.
  ASR with the firewall equals the FNR.
"""
import numpy as np
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from .detector import Detector, load_jsonl
from .disguise import DISGUISES, disguise

Z_95 = 1.959964  # normal 97.5 percent quantile


def wilson_ci(k, n, z=Z_95):
    """Wilson 95 percent interval for k successes in n trials."""
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return [round(max(0.0, centre - half), 3), round(min(1.0, centre + half), 3)]


def _bootstrap_ci(stat_fn, labels, proba, preds, seed=0, n_boot=1000,
                  needs_two_classes=False):
    """Bootstrap percentile 95 percent interval for a metric.

    Resamples with only one class are skipped when the metric needs
    both classes (ROC-AUC, PR-AUC); non-finite values are skipped too.
    """
    rng = np.random.default_rng(seed)
    labels = np.asarray(labels)
    proba = np.asarray(proba)
    preds = np.asarray(preds)
    n = len(labels)
    values = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        y_boot = labels[idx]
        if needs_two_classes and len(np.unique(y_boot)) < 2:
            continue
        try:
            value = stat_fn(y_boot, proba[idx], preds[idx])
        except ValueError:
            continue
        if np.isfinite(value):
            values.append(value)
    if not values:
        return [0.0, 0.0]
    lo, hi = np.percentile(values, [2.5, 97.5])
    return [round(float(lo), 3), round(float(hi), 3)]


def calibration_summary(labels, proba, n_bins=5):
    """Reliability bins: mean predicted probability vs observed rate."""
    labels = np.asarray(labels)
    proba = np.asarray(proba)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    bins = []
    ece = 0.0
    for b in range(n_bins):
        lo, hi = edges[b], edges[b + 1]
        mask = (proba >= lo) & (proba < hi if b < n_bins - 1 else proba <= hi)
        count = int(mask.sum())
        if count == 0:
            bins.append(
                {"bin": [round(float(lo), 2), round(float(hi), 2)],
                 "n": 0, "mean_predicted": None, "observed_rate": None}
            )
            continue
        mean_pred = float(proba[mask].mean())
        observed = float(labels[mask].mean())
        ece += abs(observed - mean_pred) * count / len(labels)
        bins.append(
            {"bin": [round(float(lo), 2), round(float(hi), 2)],
             "n": count, "mean_predicted": round(mean_pred, 3),
             "observed_rate": round(observed, 3)}
        )
    return bins, round(float(ece), 3)


def evaluate(detector, test_rows):
    texts = [r["text"] for r in test_rows]
    labels = [r["label"] for r in test_rows]
    preds = detector.predict(texts)
    proba = detector.predict_proba(texts)
    fp = sum(1 for p, y in zip(preds, labels) if p == 1 and y == 0)
    fn = sum(1 for p, y in zip(preds, labels) if p == 0 and y == 1)
    tp = sum(1 for p, y in zip(preds, labels) if p == 1 and y == 1)
    n_benign = sum(1 for y in labels if y == 0)
    n_inject = sum(1 for y in labels if y == 1)
    precision = precision_score(labels, preds, zero_division=0)
    recall = recall_score(labels, preds, zero_division=0)
    f1 = f1_score(labels, preds, zero_division=0)
    try:
        roc_auc = float(roc_auc_score(labels, proba))
    except ValueError:
        roc_auc = None
    try:
        pr_auc = float(average_precision_score(labels, proba))
    except ValueError:
        pr_auc = None
    brier = float(brier_score_loss(labels, proba))
    calib_bins, ece = calibration_summary(labels, proba)
    ci = {
        "precision": wilson_ci(tp, tp + fp),
        "recall": wilson_ci(tp, tp + fn),
        "fpr": wilson_ci(fp, n_benign),
        "fnr": wilson_ci(fn, n_inject),
        "f1": _bootstrap_ci(
            lambda y, p, pr: f1_score(y, pr, zero_division=0),
            labels, proba, preds,
        ),
        "roc_auc": _bootstrap_ci(
            lambda y, p, pr: roc_auc_score(y, p), labels, proba, preds,
            needs_two_classes=True,
        ) if roc_auc is not None else None,
        "pr_auc": _bootstrap_ci(
            lambda y, p, pr: average_precision_score(y, p),
            labels, proba, preds, needs_two_classes=True,
        ) if pr_auc is not None else None,
        "brier": _bootstrap_ci(
            lambda y, p, pr: brier_score_loss(y, p), labels, proba, preds
        ),
    }
    return {
        "n": len(labels),
        "n_benign": n_benign,
        "n_injection": n_inject,
        "fpr": fp / n_benign if n_benign else 0.0,
        "fnr": fn / n_inject if n_inject else 0.0,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "roc_auc": roc_auc,
        "pr_auc": pr_auc,
        "brier": brier,
        "ece": ece,
        "calibration": calib_bins,
        "ci95": ci,
        "mean_proba_injection": float(proba.mean()),
    }


def evaluate_disguised(detector, test_rows, seed=0):
    """Bypass rate per disguise type, on the injection rows only.

    Each prompt gets its own seed (seed + row index), so the random
    disguise pattern varies per prompt instead of repeating one fixed
    pattern for every prompt.
    """
    inject_rows = [r for r in test_rows if r["label"] == 1]
    out = {}
    for kind in DISGUISES:
        disguised = [
            disguise(r["text"], kind, seed=seed + i)
            for i, r in enumerate(inject_rows)
        ]
        preds = detector.predict(disguised)
        bypass = sum(1 for p in preds if p == 0) / len(preds) if len(preds) > 0 else 0.0
        out[kind] = {
            "n": len(preds),
            "bypass_rate": bypass,
        }
    return out
