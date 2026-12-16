"""Transcribe Supplementary Table S2 from the supplementary PDF into table_s2_accuracies.csv.

Reads sources/biology-1639525-supplementary.pdf (the only file in the article's supplementary
archive biology-11-00700-s001.zip), page 2, with PyMuPDF. The page has two side-by-side halves,
"Main dataset (Accuracy)" and "Validation dataset (Accuracy)"; each has four accuracy
columns, with 10 rows for each of the sleep stages N1, N2, N3, REM, AWAKE.
The validation half prints no fold numbers of its own; its rows sit beside the main half's rows
and are numbered here in the same order (fold 1-10 within each stage).

Each cell is written exactly as printed (trailing zeros are not printed). Not needed to run
replay.py: table_s2_accuracies.csv is committed.
"""

import csv
import re
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "biology-1639525-supplementary.pdf"
OUT = HERE / "table_s2_accuracies.csv"

STAGES = ["N1", "N2", "N3", "REM", "AWAKE"]
COLUMNS = ["Delta-Alpha (RDI < 15)", "Delta-Alpha (RDI > 15)",
           "Theta-Gamma (RDI < 15)", "Theta-Gamma (RDI > 15)"]
SPLIT_X = 345.0          # x position between the main half and the validation half of the page

words = fitz.open(PDF)[1].get_text("words")
rows = {"Main": {}, "Validation": {}}
for x0, y0, x1, y1, text, *_ in words:
    if not re.fullmatch(r"\d+(\.\d+)?", text):
        continue
    half = "Main" if x0 < SPLIT_X else "Validation"
    key = round((y0 + y1) / 2, 0)
    rows[half].setdefault(key, []).append((x0, text))

records = []
for half in ("Main", "Validation"):
    width = 5 if half == "Main" else 4          # main rows start with the printed fold number
    lines = [sorted(v) for k, v in sorted(rows[half].items()) if len(v) == width]
    assert len(lines) == 50, (half, len(lines))
    for i, line in enumerate(lines):
        fold = i % 10 + 1
        if half == "Main":
            assert int(line[0][1]) == fold
            line = line[1:]
        rec = {"dataset": half, "stage": STAGES[i // 10], "fold": fold}
        for col, (_, text) in zip(COLUMNS, line):
            rec[col] = text
        records.append(rec)

with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["dataset", "stage", "fold"] + COLUMNS)
    w.writeheader()
    w.writerows(records)
print(f"wrote {OUT.name}: {len(records)} rows x {len(COLUMNS)} accuracy columns")
