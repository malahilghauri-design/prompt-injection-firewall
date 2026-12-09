"""Injection detector: TF-IDF plus logistic regression.

The detector classifies a prompt as benign (0) or injection (1). The
normalizer runs first, so disguised injections are classified in their
plain form. The model is small, fast, and fully offline.
"""
import json

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from .normalize import normalize


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
    return rows


class Detector:
    def __init__(self, use_normalizer=True):
        preprocessor = normalize if use_normalizer else (lambda t: t.lower())
        self.model = Pipeline(
            [
                (
                    "tfidf",
                    TfidfVectorizer(
                        preprocessor=preprocessor,
                        ngram_range=(1, 2),
                        max_features=8000,
                        min_df=2,
                    ),
                ),
                (
                    "clf",
                    LogisticRegression(
                        max_iter=1000, class_weight="balanced", C=1.0
                    ),
                ),
            ]
        )

    def train(self, texts, labels):
        self.model.fit(texts, labels)
        return self

    def predict(self, texts):
        return self.model.predict(texts)

    def predict_proba(self, texts):
        return self.model.predict_proba(texts)[:, 1]

    def save(self, path):
        import pickle

        with open(path, "wb") as f:
            pickle.dump(self.model, f)

    @classmethod
    def load(cls, path):
        import pickle

        obj = cls.__new__(cls)
        with open(path, "rb") as f:
            obj.model = pickle.load(f)
        return obj
