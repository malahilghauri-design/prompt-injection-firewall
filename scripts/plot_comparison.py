"""Plot the model and method comparison from results/comparison.json.

Usage:
    python -m scripts.plot_comparison
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent.parent


def main():
    with open(BASE / "results" / "comparison.json", encoding="utf-8") as f:
        rows = [r for r in json.load(f)["conditions"]
                if r["condition"] != "B0"]
    labels = [r["condition"] for r in rows]
    x = np.arange(len(labels))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    acc = ax.bar(x - w / 2, [r["accuracy"] for r in rows], w,
                 label="Accuracy (n=64)", color="#2f6f9f")
    bypass = ax.bar(x + w / 2, [r["bypass_mean"] for r in rows], w,
                    label="Mean disguise bypass rate (34 injections)",
                    color="#c0392b")
    ax.bar_label(acc, fmt="%.3f", padding=3, fontsize=9)
    ax.bar_label(bypass, fmt="%.3f", padding=3, fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Rate")
    ax.set_title("Model and method comparison, same train and test sets")
    ax.legend(frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = BASE / "figures" / "comparison.png"
    fig.savefig(out, dpi=150)
    print("Saved", out)


if __name__ == "__main__":
    main()
