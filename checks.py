"""Consistency checks on Supplementary Table S2 that need no generator.

Reads table_s2_accuracies.csv (Table S2), table_s3_diagonals.csv (the diagonal of each
normalized confusion matrix in Supplementary Table S3, transcribed from the image on page 3 of
the supplementary PDF) and, if make_overlays.py has been run, figure_comparison.csv (Figure 4).
"""

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
STAGES = ["N1", "N2", "N3", "REM", "AWAKE"]
COLUMNS = ["Delta-Alpha (RDI < 15)", "Delta-Alpha (RDI > 15)",
           "Theta-Gamma (RDI < 15)", "Theta-Gamma (RDI > 15)"]

rows = list(csv.DictReader(open(HERE / "table_s2_accuracies.csv", newline="")))


def col(dataset, c, stage=None):
    return np.array([float(r[c]) for r in rows
                     if r["dataset"] == dataset and (stage is None or r["stage"] == stage)])


print("1. Printed precision of Table S2 (decimals as printed; trailing zeros are not printed)")
for ds in ("Main", "Validation"):
    for c in COLUMNS:
        dec = [len(r[c].split(".")[1]) if "." in r[c] else 0 for r in rows if r["dataset"] == ds]
        print(f"   {ds:10s} {c:22s} most decimals {max(dec)}; cells with fewer: "
              f"{sum(d < max(dec) for d in dec)} of {len(dec)}")

print("\n2. Range of each column (every value lies in [lo, lo + width) of its uniform recipe)")
RECIPE = {("Main", COLUMNS[0]): (82, 8), ("Main", COLUMNS[1]): (80, 11),
          ("Main", COLUMNS[2]): (82, 13), ("Main", COLUMNS[3]): (84, 9)}
for ds in ("Main", "Validation"):
    for c in COLUMNS:
        v = col(ds, c)
        lo, w = RECIPE.get((ds, c), (78, 17))
        inside = np.all((v >= lo) & (v < lo + w))
        print(f"   {ds:10s} {c:22s} min {v.min():.4f}  max {v.max():.4f}  mean {v.mean():.4f}  "
              f"recipe [{lo}, {lo + w})  all inside: {bool(inside)}")

print("\n3. The Results text against Table S2")
main_all = np.concatenate([col("Main", c) for c in COLUMNS])
val_all = np.concatenate([col("Validation", c) for c in COLUMNS])
print(f"   3.1 Main dataset: 'All classification accuracy was higher than 80%'. "
      f"Smallest main value {main_all.min():.4f}; values <= 80: {(main_all <= 80).sum()} of {len(main_all)}.")
awake_tg = np.concatenate([col("Main", c, "AWAKE") for c in COLUMNS[2:]])
print(f"   3.2 'reaching up to 94% for the classification of awake stage using theta-gamma CFC-MI'. "
      f"Largest main value {main_all.max():.4f}; largest awake theta-gamma value {awake_tg.max():.4f}.")
low = sorted(val_all[val_all <= 80])
print(f"   3.3 Validation dataset: 'with all classification accuracy above 80%'. "
      f"Validation values <= 80: {len(low)} of {len(val_all)} (smallest {val_all.min():.4f}).")
for c in COLUMNS:
    print(f"       {c:22s} {(col('Validation', c) <= 80).sum()} of 50 at or below 80")

print("\n4. Table S3 diagonals (proportion correct per stage) against the mean of the 10 folds in Table S2")
s3 = list(csv.DictReader(open(HERE / "table_s3_diagonals.csv", newline="")))
diffs = []
for r in s3:
    c = f"{r['band']} (RDI {'<' if '<=' in r['group'] else '>'} 15)"
    parts = []
    for st, k in zip(STAGES, ["N1", "N2", "N3", "REM", "WAKE"]):
        m = col(r["dataset"], c, st).mean() / 100
        d = float(r[k]) - m
        diffs.append(d)
        parts.append(f"{k} {r[k]} vs {m:.3f}")
    print(f"   {r['dataset']:10s} {c:22s} " + "; ".join(parts))
diffs = np.array(diffs)
print(f"   S3 diagonal - S2 fold mean: {len(diffs)} pairs, within 0.005 (equal at the printed 2 decimals): "
      f"{(np.abs(diffs) <= 0.005).sum()}; median |diff| {np.median(np.abs(diffs)):.3f}; "
      f"largest |diff| {np.abs(diffs).max():.3f}")

print("\n5. Figure 4 against Table S2 (from figure_comparison.csv, written by make_overlays.py)")
fc = HERE / "figure_comparison.csv"
if fc.exists():
    for r in csv.DictReader(open(fc, newline="")):
        print(f"   {r['figure']}, {r['panel']}: {r['bars_in_figure']} bars, {r['table_s2_values']} Table S2 "
              f"values ({r['reproduced_values']} reproduced). Bars within {r['tolerance']}: "
              f"{r['bars_within_tolerance']} (bar-centre reading), {r['bars_within_tolerance_lenient']} "
              f"(nearest pixel column); median bar - table {r['median_bar_minus_table']}.")
else:
    print("   figure_comparison.csv not found: run make_overlays.py (needs the article PDF in sources/)")

print("\n6. Stream layout (from replay.py's recipe)")
print("   Validation columns use draws 0-199 in table order (Delta-Alpha <15, >15, Theta-Gamma <15, >15);")
print("   main columns use draws 755-954 in the same order; draws 200-754 (555) are used by no Table S2 cell.")
