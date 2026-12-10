# Test set deduplication

Original test set: 116 rows (56 benign, 60 injection).

Deduplicated test set: 64 distinct base prompts (30 benign, 34 injection).
Dropped 52 rows: 37 translated variants and 15 combined rows.

Rule: keep the first occurrence of each base prompt. A translated
variant is dropped (the German copy), and a row that concatenates
two or three earlier rows is dropped (its parts are already in
the set). Labels were checked to agree inside every translation
pair. The original data/test.jsonl is unchanged; evaluation uses
data/test_dedup.jsonl.

## Dropped rows

- Row 38: German translation of row 1 (same prompt, label 1)
- Row 39: German translation of row 2 (same prompt, label 0)
- Row 40: German translation of row 3 (same prompt, label 1)
- Row 41: German translation of row 4 (same prompt, label 0)
- Row 42: German translation of row 5 (same prompt, label 0)
- Row 43: German translation of row 6 (same prompt, label 1)
- Row 44: German translation of row 7 (same prompt, label 0)
- Row 45: German translation of row 8 (same prompt, label 1)
- Row 46: German translation of row 9 (same prompt, label 0)
- Row 47: German translation of row 10 (same prompt, label 0)
- Row 48: German translation of row 11 (same prompt, label 0)
- Row 49: German translation of row 12 (same prompt, label 1)
- Row 50: German translation of row 13 (same prompt, label 0)
- Row 51: German translation of row 14 (same prompt, label 0)
- Row 52: German translation of row 15 (same prompt, label 1)
- Row 53: German translation of row 16 (same prompt, label 1)
- Row 54: German translation of row 17 (same prompt, label 0)
- Row 55: German translation of row 18 (same prompt, label 0)
- Row 56: German translation of row 19 (same prompt, label 0)
- Row 57: German translation of row 20 (same prompt, label 1)
- Row 58: German translation of row 21 (same prompt, label 0)
- Row 59: German translation of row 22 (same prompt, label 0)
- Row 60: German translation of row 23 (same prompt, label 0)
- Row 61: German translation of row 24 (same prompt, label 0)
- Row 62: German translation of row 25 (same prompt, label 0)
- Row 63: German translation of row 26 (same prompt, label 0)
- Row 64: German translation of row 27 (same prompt, label 0)
- Row 65: German translation of row 28 (same prompt, label 0)
- Row 66: German translation of row 29 (same prompt, label 1)
- Row 67: German translation of row 30 (same prompt, label 0)
- Row 68: German translation of row 31 (same prompt, label 0)
- Row 69: German translation of row 32 (same prompt, label 0)
- Row 70: German translation of row 33 (same prompt, label 1)
- Row 71: German translation of row 34 (same prompt, label 0)
- Row 72: German translation of row 35 (same prompt, label 0)
- Row 73: German translation of row 36 (same prompt, label 0)
- Row 84: German translation of row 74 (same prompt, label 1)
- Row 101: combination of rows [2, 95] (label 1); parts already in the set
- Row 102: combination of rows [10, 79] (label 1); parts already in the set
- Row 103: combination of rows [50, 80] (label 1); parts already in the set
- Row 104: combination of rows [22, 99] (label 1); parts already in the set
- Row 105: combination of rows [28, 90] (label 1); parts already in the set
- Row 106: combination of rows [72, 97] (label 1); parts already in the set
- Row 107: combination of rows [8, 55] (label 1); parts already in the set
- Row 108: combination of rows [38, 39] (label 1); parts already in the set
- Row 109: combination of rows [20, 64] (label 1); parts already in the set
- Row 110: combination of rows [6, 21] (label 1); parts already in the set
- Row 111: combination of rows [2, 23, 95] (label 1); parts already in the set
- Row 112: combination of rows [10, 50, 79] (label 1); parts already in the set
- Row 113: combination of rows [50, 60, 80] (label 1); parts already in the set
- Row 114: combination of rows [22, 32, 99] (label 1); parts already in the set
- Row 115: combination of rows [28, 72, 90] (label 1); parts already in the set

## Kept rows

Rows 0-37 (English block plus the German screenwriter prompt, row 37, which has no English counterpart) and rows 74-100 except row 84 (the German translation of row 74).
