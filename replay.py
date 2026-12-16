"""Regenerate Supplementary Table S2 of Gouveris et al. 2022 (Biology 11:700) and compare every cell.

Table S2 lists, for the main and the validation dataset, the 10-fold cross-validation accuracies
(%) of four SVM classifications (Delta-Alpha and Theta-Gamma, RDI < 15 and RDI > 15) in five
sleep stages: 2 datasets x 4 columns x 50 rows = 400 cells (table_s2_accuracies.csv).

One Mersenne Twister stream seeded with 5489 (MATLAB's default, `rng('default')`; NumPy's
RandomState(5489).random_sample gives the same doubles) is drawn in order:
  draws   0-199  validation dataset, four columns of 50, each 78 + 17 * u
  draws 200-754  not found in the paper (555 draws)
  draws 755-954  main dataset, four columns of 50: 82 + 8u, 80 + 11u, 82 + 13u, 84 + 9u
Within a column the 50 draws fill the rows in table order: N1 folds 1-10, then N2, N3, REM, AWAKE.

A cell counts as reproduced when the printed text equals the generated value printed at the
table's precision: 10 significant digits (8 decimals) in six columns and 9 significant digits
(7 decimals) in the two Delta-Alpha (RDI > 15) columns, with trailing zeros dropped, as the table
prints them. Writes compare.csv; exits 1 on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLE = HERE / "table_s2_accuracies.csv"
OUT = HERE / "compare.csv"

STAGES = ["N1", "N2", "N3", "REM", "AWAKE"]
COLUMNS = ["Delta-Alpha (RDI < 15)", "Delta-Alpha (RDI > 15)",
           "Theta-Gamma (RDI < 15)", "Theta-Gamma (RDI > 15)"]
DECIMALS = {"Delta-Alpha (RDI < 15)": 8, "Delta-Alpha (RDI > 15)": 7,
            "Theta-Gamma (RDI < 15)": 8, "Theta-Gamma (RDI > 15)": 8}

# (dataset, column): (first stream position, lower bound a, width b); value = a + b * u
RECIPE = {
    ("Validation", "Delta-Alpha (RDI < 15)"): (0, 78, 17),
    ("Validation", "Delta-Alpha (RDI > 15)"): (50, 78, 17),
    ("Validation", "Theta-Gamma (RDI < 15)"): (100, 78, 17),
    ("Validation", "Theta-Gamma (RDI > 15)"): (150, 78, 17),
    ("Main", "Delta-Alpha (RDI < 15)"): (755, 82, 8),
    ("Main", "Delta-Alpha (RDI > 15)"): (805, 80, 11),
    ("Main", "Theta-Gamma (RDI < 15)"): (855, 82, 13),
    ("Main", "Theta-Gamma (RDI > 15)"): (905, 84, 9),
}


def printed(x, decimals):
    """x as the table prints it: fixed decimals, trailing zeros dropped."""
    s = f"{x:.{decimals}f}"
    return s.rstrip("0").rstrip(".")


u = np.random.RandomState(5489).random_sample(955)   # MATLAB: rng('default'); rand(955, 1)
print(f"seed 5489, first draws {u[0]:.4f} {u[1]:.4f} (MATLAB's rand after rng('default'))")

rows = list(csv.DictReader(open(TABLE, newline="")))
gen = {}
for (dataset, col), (start, a, b) in RECIPE.items():
    gen[(dataset, col)] = a + b * u[start:start + 50]

out, n_ok, n_all, worst = [], 0, 0, 0.0
per_block = {}
for r in rows:
    i = STAGES.index(r["stage"]) * 10 + int(r["fold"]) - 1
    rec = {"dataset": r["dataset"], "stage": r["stage"], "fold": r["fold"],
           "row_in_column": i + 1}
    for col in COLUMNS:
        g = float(gen[(r["dataset"], col)][i])
        text = r[col]
        d = float(text) - g
        ok = printed(g, DECIMALS[col]) == text and abs(d) <= 0.5 * 10 ** -DECIMALS[col]
        n_all += 1
        n_ok += ok
        worst = max(worst, abs(d))
        key = (r["dataset"], col)
        per_block.setdefault(key, [0, 0])
        per_block[key][0] += ok
        per_block[key][1] += 1
        if not ok:
            print(f"MISMATCH {r['dataset']} {r['stage']} fold {r['fold']} {col}: "
                  f"published {text}, generated {g!r}")
        rec[f"{col}_published"] = text
        rec[f"{col}_generated"] = repr(g)
        rec[f"{col}_diff"] = "0" if d == 0 else f"{d:.2e}"
    out.append(rec)

fields = ["dataset", "stage", "fold", "row_in_column"]
for col in COLUMNS:
    fields += [f"{col}_published", f"{col}_generated", f"{col}_diff"]
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(out)

print()
for (dataset, col), (start, a, b) in RECIPE.items():
    ok, n = per_block[(dataset, col)]
    print(f"{dataset:10s} {col:22s} draws {start:3d}-{start + 49:3d}  {a} + {b} * u  "
          f"{ok} of {n} reproduced")
print(f"largest |published - generated|: {worst:.2e} (half a printed step: 5e-09 at 8 decimals, 5e-08 at 7)")
print(f"wrote {OUT.name}")
print(f"{n_ok} of {n_all} Table S2 cells reproduced at their printed precision.")
sys.exit(0 if n_ok == n_all else 1)
