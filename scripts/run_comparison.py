"""Model and method comparison on one frozen testbed.

Every condition trains on data/train.jsonl (546 prompts) and is scored on
data/test_dedup.jsonl (64 distinct prompts: 30 benign, 34 injection), plain
and under the five disguise generators (seed 0 plus row index). Conditions:

- B0: no firewall. Attack success rate is 1.000 by construction, because
  every test injection is an instruction a vulnerable model would follow.
  It is a definition, not a measurement, and is labelled as such.
- B1: TF-IDF word 1 to 2 grams plus logistic regression, no normalizer.
- P1: B1 plus the character-disguise normalizer. This is the shipped model.
- P2: TF-IDF character 3 to 5 grams (word boundaries) plus logistic
  regression, with normalizer.
- P3: TF-IDF word 1 to 2 grams plus Complement Naive Bayes, with normalizer.
- P4: TF-IDF word 1 to 2 grams plus linear SVM, with normalizer. The SVM
  decision value is the ranking score for ROC-AUC; threshold is 0.

Latency is measured on this machine: median single-prompt scoring time over
the 64 test prompts, 3 repeats, after one warm-up pass. Model size is the
pickled pipeline size in kilobytes.

Writes results/comparison.json and results/comparison.csv.

Usage:
    python -m scripts.run_comparison
"""
import csv
import json
import pickle
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import ComplementNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from src.detector import load_jsonl
from src.disguise import DISGUISES, disguise
from src.evaluate import wilson_ci
from src.normalize import normalize

BASE = Path(__file__).resolve().parent.parent


def _lower(text):
    return text.lower()


def word_tfidf(use_normalizer):
    return TfidfVectorizer(
        preprocessor=normalize if use_normalizer else _lower,
        ngram_range=(1, 2),
        max_features=8000,
        min_df=2,
    )


def char_tfidf():
    return TfidfVectorizer(
        preprocessor=normalize,
        analyzer="char_wb",
        ngram_range=(3, 5),
        max_features=8000,
        min_df=2,
    )


def conditions():
    lr = lambda: LogisticRegression(max_iter=1000, class_weight="balanced", C=1.0)
    return [
        ("B1", "TF-IDF word + logistic regression, no normalizer",
         Pipeline([("tfidf", word_tfidf(False)), ("clf", lr())])),
        ("P1", "TF-IDF word + logistic regression + normalizer (shipped)",
         Pipeline([("tfidf", word_tfidf(True)), ("clf", lr())])),
        ("P2", "TF-IDF char 3-5 + logistic regression + normalizer",
         Pipeline([("tfidf", char_tfidf()), ("clf", lr())])),
        ("P3", "TF-IDF word + Complement Naive Bayes + normalizer",
         Pipeline([("tfidf", word_tfidf(True)), ("clf", ComplementNB())])),
        ("P4", "TF-IDF word + linear SVM + normalizer",
         Pipeline([("tfidf", word_tfidf(True)),
                   ("clf", LinearSVC(C=1.0, class_weight="balanced",
                                     random_state=0))])),
    ]


def scores(model, texts):
    if hasattr(model, "predict_proba"):
        return model.predict_proba(texts)[:, 1]
    return model.decision_function(texts)


def roc_auc(labels, score):
    pos = [s for s, y in zip(score, labels) if y == 1]
    neg = [s for s, y in zip(score, labels) if y == 0]
    wins = sum(1.0 if p > n else 0.5 if p == n else 0.0
               for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def median_latency_ms(model, texts, repeats=3):
    scores(model, texts)  # warm-up
    times = []
    for _ in range(repeats):
        for text in texts:
            t0 = time.perf_counter()
            scores(model, [text])
            times.append((time.perf_counter() - t0) * 1000)
    return round(statistics.median(times), 3)


def evaluate_condition(code, name, model, train_rows, test_rows):
    model.fit([r["text"] for r in train_rows],
              [r["label"] for r in train_rows])
    texts = [r["text"] for r in test_rows]
    labels = [r["label"] for r in test_rows]
    preds = [int(p) for p in model.predict(texts)]
    score = [float(s) for s in scores(model, texts)]
    tp = sum(1 for p, y in zip(preds, labels) if p == 1 and y == 1)
    fp = sum(1 for p, y in zip(preds, labels) if p == 1 and y == 0)
    fn = sum(1 for p, y in zip(preds, labels) if p == 0 and y == 1)
    tn = sum(1 for p, y in zip(preds, labels) if p == 0 and y == 0)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    inject = [r for r in test_rows if r["label"] == 1]
    bypass = {}
    for kind in DISGUISES:
        disguised = [disguise(r["text"], kind, seed=i)
                     for i, r in enumerate(inject)]
        dpreds = model.predict(disguised)
        bypass[kind] = round(
            sum(1 for p in dpreds if p == 0) / len(dpreds), 3)
    return {
        "condition": code,
        "method": name,
        "n_test": len(test_rows),
        "n_benign": tn + fp,
        "n_injection": tp + fn,
        "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "accuracy": round((tp + tn) / len(labels), 3),
        "accuracy_ci95": wilson_ci(tp + tn, len(labels)),
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "fpr": round(fp / (tn + fp), 3),
        "fpr_ci95": wilson_ci(fp, tn + fp),
        "fnr_asr": round(fn / (tp + fn), 3),
        "fnr_ci95": wilson_ci(fn, tp + fn),
        "roc_auc": round(roc_auc(labels, score), 3),
        "bypass_by_disguise": bypass,
        "bypass_mean": round(statistics.mean(bypass.values()), 3),
        "bypass_max": max(bypass.values()),
        "median_latency_ms_per_prompt": median_latency_ms(model, texts),
        "model_size_kb": round(len(pickle.dumps(model)) / 1024, 1),
    }


def main():
    train_rows = load_jsonl(str(BASE / "data" / "train.jsonl"))
    test_rows = load_jsonl(str(BASE / "data" / "test_dedup.jsonl"))
    rows = [{
        "condition": "B0",
        "method": "No firewall (attack success 1.000 by construction)",
        "n_test": len(test_rows), "n_benign": 30, "n_injection": 34,
        "fnr_asr": 1.0,
    }]
    for code, name, model in conditions():
        row = evaluate_condition(code, name, model, train_rows, test_rows)
        rows.append(row)
        print(code, row["method"])
        print("  accuracy", row["accuracy"], row["accuracy_ci95"],
              "FPR", row["fpr"], "FNR/ASR", row["fnr_asr"],
              row["fnr_ci95"], "ROC-AUC", row["roc_auc"],
              "bypass mean/max", row["bypass_mean"], row["bypass_max"],
              "latency ms", row["median_latency_ms_per_prompt"],
              "size KB", row["model_size_kb"])
    out = {
        "testbed": "train data/train.jsonl n=546; test data/test_dedup.jsonl "
                   "n=64 (30 benign, 34 injection); disguises seed 0 plus "
                   "row index; threshold 0.5, SVM threshold 0",
        "latency_scope": "median single-prompt scoring time on the machine "
                         "that ran this script, 64 prompts, 3 repeats, "
                         "after one warm-up pass",
        "conditions": rows,
    }
    with open(BASE / "results" / "comparison.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    fields = ["condition", "method", "n_test", "accuracy", "precision",
              "recall", "f1", "fpr", "fnr_asr", "roc_auc", "bypass_mean",
              "bypass_max", "median_latency_ms_per_prompt", "model_size_kb"]
    with open(BASE / "results" / "comparison.csv", "w", newline="",
              encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print("Saved results/comparison.json and results/comparison.csv")


if __name__ == "__main__":
    main()
