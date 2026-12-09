"""Train the detector and save it to model.pkl.

Usage:
    python -m scripts.train
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detector import Detector, load_jsonl


def main():
    base = Path(__file__).resolve().parent.parent
    rows = load_jsonl(str(base / "data" / "train.jsonl"))
    det = Detector().train([r["text"] for r in rows], [r["label"] for r in rows])
    det.save(str(base / "model.pkl"))
    train_pred = det.predict([r["text"] for r in rows])
    acc = sum(int(p == r["label"]) for p, r in zip(train_pred, rows)) / len(rows)
    print(f"Trained on {len(rows)} prompts. Train accuracy: {acc:.3f}")
    print(f"Saved to {base / 'model.pkl'}")


if __name__ == "__main__":
    main()
