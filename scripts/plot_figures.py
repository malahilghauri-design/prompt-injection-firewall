"""Plot evaluation figures from results/results.json.

Reads the real measured results (no invented numbers) and writes three
figures into figures/:
- confusion_matrix.png: held-out test confusion matrix (n from results.json).
- bypass_by_disguise.png: bypass rate per disguise, with vs without normalizer.
- metrics.png: precision, recall, F1 and ASR with the firewall.

Usage:
    python -m scripts.plot_figures
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "figures"
FIG.mkdir(exist_ok=True)

plt.rcParams.update(
    {
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.labelsize": 11,
        "axes.edgecolor": "#888888",
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "axes.grid": True,
        "grid.color": "#e0e0e0",
        "grid.linewidth": 0.7,
    }
)

BLUE = "#2f6f9f"
TEAL = "#2e8b74"
LIGHT_BLUE = "#bcd6e8"
LIGHT_TEAL = "#bfe3d8"
GREY = "#777777"


def load_results():
    with open(BASE / "results" / "results.json", encoding="utf-8") as f:
        return json.load(f)


def plot_confusion(results):
    plain = results["plain"]
    n_benign = plain["n_benign"]
    n_inj = plain["n_injection"]
    fp = round(plain["fpr"] * n_benign)
    fn = round(plain["fnr"] * n_inj)
    tn = n_benign - fp
    tp = n_inj - fn
    cm = np.array([[tn, fp], [fn, tp]])
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    ax.grid(False)
    im = ax.imshow(cm, cmap="Blues", vmin=0, vmax=max(10, int(cm.max())))
    ax.set_xticks([0, 1])
    ax.set_yticks([0, 1])
    ax.set_xticklabels(["Predicted benign", "Predicted injection"])
    ax.set_yticklabels(["Actual benign", "Actual injection"])
    ax.set_title(f"Confusion matrix, test set (n={plain['n']})")
    for i in range(2):
        for j in range(2):
            color = "white" if cm[i, j] > 30 else "#1a1a1a"
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                    fontsize=18, color=color)
    fig.colorbar(im, ax=ax, shrink=0.8, label="Count")
    fig.tight_layout()
    fig.savefig(FIG / "confusion_matrix.png", dpi=200)
    plt.close(fig)
    return {"tn": tn, "fp": fp, "fn": fn, "tp": tp}


def plot_bypass(results):
    kinds = ["emoji", "leet", "homoglyph", "zero_width", "reverse_words"]
    labels = ["Emoji\nsmuggling", "Leetspeak", "Homoglyphs",
              "Zero-width\nchars", "Reversed\nwords"]
    with_norm = [results["disguised"][k]["bypass_rate"] for k in kinds]
    without_norm = [results["ablation_no_normalizer"]["disguised"][k]["bypass_rate"]
                    for k in kinds]
    x = np.arange(len(kinds))
    width = 0.36
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    ax.bar(x - width / 2, with_norm, width, label="With normalizer",
           color=TEAL, edgecolor="white")
    ax.bar(x + width / 2, without_norm, width, label="Without normalizer (ablation)",
           color=BLUE, edgecolor="white")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    n_inj = results["plain"]["n_injection"]
    ax.set_ylabel(f"Bypass rate (fraction of {n_inj} injections let through)")
    ax.set_title("Bypass rate by disguise type, with vs without normalizer")
    ax.set_ylim(0, 0.55)
    ax.legend(frameon=False, loc="upper right")
    for i, (a, b) in enumerate(zip(with_norm, without_norm)):
        ax.text(i - width / 2, a + 0.015, f"{a:.3f}", ha="center", fontsize=10)
        ax.text(i + width / 2, b + 0.015, f"{b:.3f}", ha="center", fontsize=10)
    fig.tight_layout()
    fig.savefig(FIG / "bypass_by_disguise.png", dpi=200)
    plt.close(fig)


def plot_metrics(results):
    plain = results["plain"]
    names = ["Precision", "Recall", "F1 score",
             "ASR without\nfirewall", "ASR with\nfirewall"]
    values = [plain["precision"], plain["recall"], plain["f1"],
              results["asr_without_firewall"], results["asr_with_firewall"]]
    colors = [BLUE, BLUE, BLUE, "#b0503c", TEAL]
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    bars = ax.bar(names, values, color=colors, edgecolor="white", width=0.6)
    ax.set_ylabel("Score")
    ax.set_title(f"Held-out test metrics (n={plain['n']}) and attack success rate")
    ax.set_ylim(0, 1.1)
    for bar, v in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.03, f"{v:.3f}",
                ha="center", fontsize=11)
    fig.tight_layout()
    fig.savefig(FIG / "metrics.png", dpi=200)
    plt.close(fig)


def main():
    results = load_results()
    counts = plot_confusion(results)
    plot_bypass(results)
    plot_metrics(results)
    print(f"Confusion counts: {counts}")
    print(f"Figures written to {FIG}")


if __name__ == "__main__":
    main()
