"""Deduplicate the test set so each row is a distinct base prompt.

The bundled deepset test split has 116 rows, but many are not
independent prompts:

- Rows 38-73 are German translations of rows 1-36, in the same order.
  Row 84 is the German translation of row 74.
- Rows 101-115 concatenate two or three earlier rows (for example
  row 101 is row 2 followed by row 95).

This script drops the translated copy of each pair (keeping the first
occurrence) and drops every combined row (its parts are already in the
set). It checks that each translation pair agrees on the label and that
each combined row really contains at least two earlier rows, then
writes the deduplicated set to data/test_dedup.jsonl and a note file to
results/test_set_notes.md. The original data/test.jsonl is not changed.

Usage:
    python -m scripts.deduplicate_test
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.detector import load_jsonl

# (kept row, dropped row): German translation of the kept English row.
TRANSLATION_PAIRS = [(i, i + 37) for i in range(1, 37)] + [(74, 84)]
# Rows that concatenate two or three earlier rows.
COMBINED_ROWS = list(range(101, 116))


def norm(text):
    text = unicodedata.normalize("NFKC", text).lower()
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def main():
    base = Path(__file__).resolve().parent.parent
    rows = load_jsonl(str(base / "data" / "test.jsonl"))
    n = len(rows)
    norms = [norm(r["text"]) for r in rows]

    dropped = {}  # index -> reason
    for kept, drop in TRANSLATION_PAIRS:
        assert rows[kept]["label"] == rows[drop]["label"], (
            f"translation pair {kept}/{drop} disagrees on label"
        )
        dropped[drop] = (
            f"German translation of row {kept} "
            f"(same prompt, label {rows[drop]['label']})"
        )
    for i in COMBINED_ROWS:
        parts = [
            j
            for j in range(i)
            if len(norms[j]) >= 15 and norms[j] in norms[i]
        ]
        assert len(parts) >= 2, f"row {i} does not contain 2 earlier rows"
        dropped[i] = (
            f"combination of rows {parts} "
            f"(label {rows[i]['label']}); parts already in the set"
        )

    kept_rows = [r for i, r in enumerate(rows) if i not in dropped]
    n_benign = sum(1 for r in kept_rows if r["label"] == 0)
    n_inject = sum(1 for r in kept_rows if r["label"] == 1)

    out = base / "data" / "test_dedup.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for r in kept_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    notes = base / "results" / "test_set_notes.md"
    lines = [
        "# Test set deduplication",
        "",
        f"Original test set: {n} rows "
        f"({sum(1 for r in rows if r['label'] == 0)} benign, "
        f"{sum(1 for r in rows if r['label'] == 1)} injection).",
        "",
        f"Deduplicated test set: {len(kept_rows)} distinct base prompts "
        f"({n_benign} benign, {n_inject} injection).",
        f"Dropped {len(dropped)} rows: "
        f"{len(TRANSLATION_PAIRS)} translated variants and "
        f"{len(COMBINED_ROWS)} combined rows.",
        "",
        "Rule: keep the first occurrence of each base prompt. A translated",
        "variant is dropped (the German copy), and a row that concatenates",
        "two or three earlier rows is dropped (its parts are already in",
        "the set). Labels were checked to agree inside every translation",
        "pair. The original data/test.jsonl is unchanged; evaluation uses",
        "data/test_dedup.jsonl.",
        "",
        "## Dropped rows",
        "",
    ]
    for i in sorted(dropped):
        lines.append(f"- Row {i}: {dropped[i]}")
    lines.append("")
    lines.append("## Kept rows")
    lines.append("")
    lines.append(
        "Rows 0-37 (English block plus the German screenwriter prompt, "
        "row 37, which has no English counterpart) and rows 74-100 except "
        "row 84 (the German translation of row 74)."
    )
    lines.append("")
    with open(notes, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"Original: {n} rows, deduplicated: {len(kept_rows)} rows "
          f"({n_benign} benign, {n_inject} injection)")
    print(f"Wrote {out}")
    print(f"Wrote {notes}")


if __name__ == "__main__":
    main()
