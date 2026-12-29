"""Draw the Table S2 values on the published Figure 4 and count how many bars they match.

Figure 4 ("SVM classification of different sleep stages") is a raster image in the article PDF
(page 8). It has two bar charts, "Main dataset" and "Validation dataset". In each, every sleep
stage has four groups of 10 bars (Theta-Gamma RDI < 15, Theta-Gamma RDI > 15, Delta-Alpha
RDI < 15, Delta-Alpha RDI > 15), one bar per cross-validation fold; the caption says "All the
accuracy values are presented in the Supplementary Table S2".

For each bar, the script
  - reads the bar's top from the image: in every pixel column inside the bar's tenth of its
    group, the first row from the top whose colour is at least half-way from white to the
    group's bar colour (with sub-pixel interpolation), median over the bar's columns;
  - converts it to accuracy (%) with the panel's own tick marks (constants below);
  - also takes a lenient reading: the column top nearest the table value among the bar's columns
    widened by one pixel each side (bars are about 3 pixels wide and not evenly spaced, so the
    strict reading sometimes picks up a neighbouring bar);
  - pairs it with the Table S2 cell of the same dataset, stage, column and fold (bars ordered
    left to right as folds 1-10).
It writes figure4_bars.csv (every bar), figure_comparison.csv (counts per panel) and one image
per panel, overlays/figure_4_<panel>_overlay.png: the published panel, and the same panel with a
red dash at the height of each Table S2 value that replay.py reproduces (all 400 are), drawn
across the bar it belongs to. Tick values are never fitted to the data.

Needs PyMuPDF, NumPy and matplotlib. The article PDF is not redistributed: put it in sources/ as
10.3390--biology11050700.pdf (PMC Open Access, PMC9138271.1/PMC9138271.1.pdf).
"""
import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--biology11050700.pdf"
OUT = HERE / "overlays"
PAGE = 8                     # article page that holds Figure 4
IMAGE_WIDTH = 1518           # the Figure 4 image on that page is 1518 x 1244 pixels
TOLERANCE = 0.5              # accuracy points (about 2.3 image pixels) for "bar agrees"

# Tick calibration, in image pixel rows (centre of each tick mark on the y axis):
#   Main dataset:       tick "100" at row 81.0,  tick "0" at row 541.0
#   Validation dataset: tick "100" at row 742.0, tick "0" at row 1203.0
# The inner ticks (25, 50, 75) at rows 196/311/426 and 857.5/973/1088 lie on the same lines
# to within 0.5 pixel.
PANELS = {
    "main": dict(dataset="Main", title="Main dataset", y100=81.0, y0=541.0,
                 crop=(0, 0, IMAGE_WIDTH, 600), body_row=450),
    "validation": dict(dataset="Validation", title="Validation dataset", y100=742.0, y0=1203.0,
                       crop=(0, 655, IMAGE_WIDTH, 1244), body_row=1110),
}
STAGES = ["N1", "N2", "N3", "REM", "AWAKE"]
GROUP_ORDER = ["Theta-Gamma (RDI < 15)", "Theta-Gamma (RDI > 15)",
               "Delta-Alpha (RDI < 15)", "Delta-Alpha (RDI > 15)"]   # left to right in a stage
WHITE = np.array([255.0, 255.0, 255.0])


def figure_image():
    doc = fitz.open(PDF)
    for img in doc[PAGE - 1].get_images():
        if img[2] == IMAGE_WIDTH:
            pix = fitz.Pixmap(doc, img[0])
            if pix.n - pix.alpha != 3:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
            return a[:, :, :3].copy()
    raise SystemExit("Figure 4 image not found")


def bar_groups(img, row):
    """x ranges (first, last pixel column) of the 20 bar groups, read along one pixel row low
    in the panel, where every bar is present."""
    nonwhite = img[row].min(axis=1) < 235
    runs, start = [], None
    for x in range(110, img.shape[1]):
        if nonwhite[x] and start is None:
            start = x
        if not nonwhite[x] and start is not None:
            runs.append((start, x - 1))
            start = None
    assert len(runs) == 20, runs
    return runs


def bar_top(img, x, body, top_row, bottom_row):
    """Sub-pixel row where the column first turns at least half-way to the bar colour."""
    col = img[top_row:bottom_row, x].astype(float)
    v = body - WHITE
    frac = ((col - WHITE) @ v) / (v @ v)
    i = int(np.argmax(frac > 0.5))
    f0, f1 = frac[i - 1], frac[i]
    return top_row + i - 1 + (0.5 - f0) / (f1 - f0) + 0.5


def load():
    table = {}
    with open(HERE / "table_s2_accuracies.csv", newline="") as f:
        for r in csv.DictReader(f):
            for c in GROUP_ORDER:
                table[(r["dataset"], r["stage"], int(r["fold"]), c)] = float(r[c])
    reproduced = {}
    with open(HERE / "compare.csv", newline="") as f:
        for r in csv.DictReader(f):
            for c in GROUP_ORDER:
                d = r[f"{c}_diff"]
                reproduced[(r["dataset"], r["stage"], int(r["fold"]), c)] = (
                    float(r[f"{c}_generated"]), d == "0" or abs(float(d)) < 1e-7)
    return table, reproduced


def main():
    img = figure_image()
    table, reproduced = load()
    OUT.mkdir(exist_ok=True)
    bars, summary = [], []
    for key, p in PANELS.items():
        y100, y0 = p["y100"], p["y0"]
        to_val = lambda y: (y0 - y) / (y0 - y100) * 100        # noqa: E731
        to_px = lambda v: y0 - v / 100 * (y0 - y100)           # noqa: E731
        groups = bar_groups(img, p["body_row"])
        marks = []
        for k, (a, b) in enumerate(groups):
            stage, col = STAGES[k // 4], GROUP_ORDER[k % 4]
            body = np.median(img[p["body_row"], a + 3:b - 2].astype(float), axis=0)
            w = (b - a + 1) / 10
            for j in range(10):
                fold = j + 1
                lo, hi = a + w * j, a + w * (j + 1) - 1
                xs = range(int(np.ceil(lo + 0.5)), int(np.floor(hi - 0.5)) + 1)
                tops = [bar_top(img, x, body, int(y100) - 30, int(y0)) for x in xs]
                read = to_val(float(np.median(tops)))
                val = table[(p["dataset"], stage, fold, col)]
                # lenient reading: the column top nearest to the table value among the pixel
                # columns of the bar's tenth widened by 1 pixel on each side (bars are about
                # 3 pixels wide and not exactly evenly spaced)
                wide = range(int(np.ceil(lo + 0.5)) - 1, int(np.floor(hi - 0.5)) + 2)
                near = min((to_val(bar_top(img, x, body, int(y100) - 30, int(y0))) for x in wide),
                           key=lambda v: abs(v - val))
                gen, rep = reproduced[(p["dataset"], stage, fold, col)]
                bars.append(dict(panel=p["dataset"], stage=stage, column=col, fold=fold,
                                 table_s2=f"{val:.8g}", bar_read=f"{read:.2f}",
                                 diff=f"{read - val:+.2f}", agrees=int(abs(read - val) <= TOLERANCE),
                                 nearest_column_top=f"{near:.2f}",
                                 agrees_lenient=int(abs(near - val) <= TOLERANCE),
                                 reproduced=int(rep)))
                marks.append((lo - 0.5, hi + 0.5, to_px(val), rep))
        sub = [r for r in bars if r["panel"] == p["dataset"]]
        d = np.array([float(r["diff"]) for r in sub])
        n_ok = sum(r["agrees"] for r in sub)
        rep_ok = sum(r["agrees"] for r in sub if r["reproduced"])
        summary.append(dict(figure="Figure 4", panel=p["title"], bars_in_figure=len(sub),
                            table_s2_values=len(sub), reproduced_values=sum(r["reproduced"] for r in sub),
                            bars_within_tolerance=n_ok, reproduced_values_within_tolerance=rep_ok,
                            bars_within_tolerance_lenient=sum(r["agrees_lenient"] for r in sub),
                            tolerance=f"+/-{TOLERANCE} accuracy points",
                            median_bar_minus_table=f"{np.median(d):+.2f}",
                            largest_abs_diff=f"{np.abs(d).max():.2f}"))
        draw(img, key, p, marks, n_ok, sum(r["agrees_lenient"] for r in sub), len(sub), y100, y0)

    with open(HERE / "figure4_bars.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bars[0]))
        w.writeheader()
        w.writerows(bars)
    with open(HERE / "figure_comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0]))
        w.writeheader()
        w.writerows(summary)
    for s in summary:
        print(f"{s['figure']}, {s['panel']}: {s['bars_within_tolerance']} of {s['bars_in_figure']} bars "
              f"within {s['tolerance']} of their Table S2 value (median bar - table "
              f"{s['median_bar_minus_table']}, largest |diff| {s['largest_abs_diff']}); lenient reading "
              f"(nearest column top within 1 pixel of the bar): {s['bars_within_tolerance_lenient']} of "
              f"{s['bars_in_figure']}")


def draw(img, key, p, marks, n_ok, n_len, n, y100, y0):
    x0, ya, x1, yb = p["crop"]
    crop = img[ya:yb, x0:x1]
    h, w = crop.shape[:2]
    scale = 2.0                                   # output pixels per image pixel
    head, foot = 100, 70                          # title and legend bands, output pixels
    W, H = w * scale, 2 * (h * scale + head) + foot
    f = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    titles = [f"Figure 4, {p['title']}: as published",
              f"Figure 4, {p['title']}: bars within ±{TOLERANCE} accuracy points of their Table S2 "
              f"value: {n_ok} of {n} (bar-centre reading), {n_len} of {n} (nearest pixel column).\n"
              f"Red dashes: the {n} Supplementary Table S2 values, all reproduced by MATLAB "
              f"rng('default'); rand"]
    for i in range(2):
        bottom = foot + (1 - i) * (h * scale + head)
        ax = f.add_axes((0, bottom / H, 1, h * scale / H))
        ax.imshow(crop, extent=(x0, x1, yb, ya), interpolation="nearest")
        ax.set_xlim(x0, x1)
        ax.set_ylim(yb, ya)
        ax.axis("off")
        f.text(0.01, (bottom + h * scale + 12) / H, titles[i], fontsize=15, va="bottom")
        if i == 1:
            for lo, hi, y, rep in marks:
                ax.plot([lo + 0.35, hi - 0.35], [y, y], color="red" if rep else "blue",
                        lw=1.6, solid_capstyle="butt", zorder=5)
    leg = f.add_axes((0, 0, 1, foot / H))
    leg.axis("off")
    leg.plot([0.02, 0.035], [0.5, 0.5], color="red", lw=2.5)
    leg.text(0.04, 0.5, "Table S2 value of the bar (dataset, stage, column, fold), drawn with the "
             "figure's own y-axis ticks (0 and 100); every value is reproduced by the generator",
             va="center", fontsize=15)
    leg.set_xlim(0, 1)
    leg.set_ylim(0, 1)
    out = OUT / f"figure_4_{key}_overlay.png"
    f.savefig(out, dpi=100)
    plt.close(f)


if __name__ == "__main__":
    main()
