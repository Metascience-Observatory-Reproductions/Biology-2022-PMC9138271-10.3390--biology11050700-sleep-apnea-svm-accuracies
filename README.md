# Reproducing data in "Reduced Cross-Frequency Coupling and Daytime Sleepiness in Obstructive Sleep Apnea Patients" with a random number generator

**Summary**

- All 400 accuracy values of Supplementary Table S2 (10-fold cross-validation accuracies of four
  SVM classifications in five sleep stages, main and validation datasets) equal the output of
  MATLAB's default random-number stream (Mersenne Twister, seed 5489), to all 9 or 10 printed
  significant digits.
- The recipe is one stream drawn in order: the four validation columns are `78 + 17*rand`
  (draws 1–200), and after 555 further draws the four main columns are `82 + 8*rand`,
  `80 + 11*rand`, `82 + 13*rand` and `84 + 9*rand` (draws 756–955).
- The paper presents these values as its classification results: Figure 4 plots them, its
  caption says "All the accuracy values are presented in the Supplementary Table S2", and the
  Results text summarises them. No statement that they were simulated was found.
- Figure 4's 400 bars agree with the Table S2 values: 384 of 400 within ±0.5 accuracy points with
  a bar-centre reading of the raster image, and 400 of 400 with a nearest-pixel-column reading.

**Paper.** Gouveris H., Koirala N., Anwar A. R., Ding H., Ludwig K., Huppertz T., Matthias C.,
Groppa S., Muthuraman M. "Reduced Cross-Frequency Coupling and Daytime Sleepiness in Obstructive
Sleep Apnea Patients." *Biology* 2022; 11(5): 700.
[doi:10.3390/biology11050700](https://doi.org/10.3390/biology11050700) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC9138271)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Supplementary Table S2 is in the article's supplementary
   file, linked from the article page ([doi:10.3390/biology11050700](https://doi.org/10.3390/biology11050700),
   "Supplementary Materials", https://www.mdpi.com/article/10.3390/biology11050700/s1), and in
   Europe PMC as `biology-11-00700-s001.zip`. The zip holds one PDF,
   `biology-1639525-supplementary.pdf`; Table S2 is on its page 2: "Main dataset (Accuracy)" on
   the left and "Validation dataset (Accuracy)" on the right, each with four columns
   (Delta-Alpha and Theta-Gamma, RDI < 15 and RDI > 15) and 50 rows (sleep stages N1, N2, N3,
   REM, AWAKE, folds 1–10). `table_s2_accuracies.csv` in this repository is a transcription of
   all 400 cells, exactly as printed (`transcribe_table_s2.py` made it from the PDF).
2. **Get the code.**

   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Biology-2022-PMC9138271-10.3390--biology11050700-sleep-apnea-svm-accuracies.git
   cd Biology-2022-PMC9138271-10.3390--biology11050700-sleep-apnea-svm-accuracies
   ```

3. **Install.** Python 3, then:

   ```
   pip install -r requirements.txt
   ```

   The replay uses NumPy's legacy `RandomState`, whose Mersenne Twister stream has not changed
   between NumPy versions and gives the same doubles as MATLAB's `rand` after `rng('default')`.
   `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**

   ```
   python replay.py
   ```

   It prints:

   ```
   seed 5489, first draws 0.8147 0.9058 (MATLAB's rand after rng('default'))

   Validation Delta-Alpha (RDI < 15) draws   0- 49  78 + 17 * u  50 of 50 reproduced
   Validation Delta-Alpha (RDI > 15) draws  50- 99  78 + 17 * u  50 of 50 reproduced
   Validation Theta-Gamma (RDI < 15) draws 100-149  78 + 17 * u  50 of 50 reproduced
   Validation Theta-Gamma (RDI > 15) draws 150-199  78 + 17 * u  50 of 50 reproduced
   Main       Delta-Alpha (RDI < 15) draws 755-804  82 + 8 * u  50 of 50 reproduced
   Main       Delta-Alpha (RDI > 15) draws 805-854  80 + 11 * u  50 of 50 reproduced
   Main       Theta-Gamma (RDI < 15) draws 855-904  82 + 13 * u  50 of 50 reproduced
   Main       Theta-Gamma (RDI > 15) draws 905-954  84 + 9 * u  50 of 50 reproduced
   largest |published - generated|: 4.96e-08 (half a printed step: 5e-09 at 8 decimals, 5e-08 at 7)
   wrote compare.csv
   400 of 400 Table S2 cells reproduced at their printed precision.
   ```

   Success is the last line `400 of 400 ...` and exit status 0. The script writes
   `compare.csv`, with the published value, the generated value and their difference for every
   cell.
5. **Check it by hand, without this repository's code.** Paste into a plain Python session:

   ```python
   import numpy as np
   u = np.random.RandomState(5489).random_sample(955)   # MATLAB: rng('default'); u = rand(955, 1)
   print([float(round(x, 8)) for x in 78 + 17 * u[0:3]])     # validation, Delta-Alpha (RDI < 15)
   print([float(round(x, 8)) for x in 82 + 8 * u[755:758]])  # main, Delta-Alpha (RDI < 15)
   print(float(round(82 + 13 * u[900], 8)))                  # main, Theta-Gamma (RDI < 15), AWAKE fold 6
   ```

   Output:

   ```
   [91.85030267, 93.39846293, 80.15877588]
   [82.49636177, 84.38595178, 82.37081012]
   94.84315155
   ```

   | printed value | Table S2 cell |
   |---|---|
   | 91.85030267, 93.39846293, 80.15877588 | Validation dataset, Delta-Alpha (RDI < 15), N1, folds 1, 2, 3 |
   | 82.49636177, 84.38595178, 82.37081012 | Main dataset, Delta-Alpha (RDI < 15), N1, folds 1, 2, 3 |
   | 94.84315155 | Main dataset, Theta-Gamma (RDI < 15), AWAKE, fold 6 (the table's largest main value) |

6. **The other language.** `octave --no-gui replay.m` (or `replay` in MATLAB) prints
   `400 of 400 Table S2 cells reproduced at their printed precision in MATLAB/Octave.`

## Table

Supplementary Table S2 is titled "All CFC-modulation index values as discussed in result
section." Its columns are headed "Main dataset (Accuracy)" and "Validation dataset (Accuracy)",
"10 fold Cross-Validation" and "Sleep Stages". The paper says what the values are:

- Methods, "2.5. Data Analysis (Statistical Analysis)": "we used a support vector machine (SVM)
  algorithm to classify the different sleep stages based on CFC-MI values from both frequency
  bands" and "The selection was checked by 10-fold cross-validation by taking 75% of the data for
  training and 25% for testing."
- Figure 4 caption: "The bar plot shows the support vector machine (SVM) classification accuracy
  of different sleep stages using the theta–gamma and delta–alpha cross frequency coupling (CFC)
  modulation indices. A group of 10 bars in each set represents the accuracy obtained for 10-fold
  cross-validation." and "All the accuracy values are presented in the Supplementary Table S2."
- Results, "3.1. First (Main) Dataset" (86 patients): "All classification accuracy was higher
  than 80%, reaching up to 94% for the classification of awake stage using theta–gamma CFC-MI as
  shown in Figure 4."
- Results, "3.2. Validation Dataset" (84 patients): "The SVM analysis for classifying sleep
  stages using CFC modulation indices for both the theta–gamma and delta–alpha frequency bands
  showed replicable results using the validation dataset with all classification accuracy above
  80%, as shown in Figure 4."
- "2.7. Data Availability": "The patients' data used in the manuscript could be made available
  to a research institute in Germany given the appropriate ethics and research approval."

## Finding

All 400 cells of Table S2 are reproduced by this program, run in MATLAB (GNU Octave's
`rng('default')` starts a different state; `replay.m` loads MATLAB's state from
`mt19937_seed5489_state.txt` instead):

```matlab
rng('default');                      % MATLAB's startup generator: Mersenne Twister, seed 5489

% Validation dataset, 50 rows each (N1 folds 1-10, N2, N3, REM, AWAKE)
val_DA_low  = 78 + 17*rand(50, 1);   % Delta-Alpha (RDI < 15)
val_DA_high = 78 + 17*rand(50, 1);   % Delta-Alpha (RDI > 15)
val_TG_low  = 78 + 17*rand(50, 1);   % Theta-Gamma (RDI < 15)
val_TG_high = 78 + 17*rand(50, 1);   % Theta-Gamma (RDI > 15)

% 555 draws that match nothing found in the paper
rand(555, 1);

% Main dataset, 50 rows each in the same order
main_DA_low  = 82 +  8*rand(50, 1);  % Delta-Alpha (RDI < 15)
main_DA_high = 80 + 11*rand(50, 1);  % Delta-Alpha (RDI > 15)
main_TG_low  = 82 + 13*rand(50, 1);  % Theta-Gamma (RDI < 15)
main_TG_high = 84 +  9*rand(50, 1);  % Theta-Gamma (RDI > 15)
```

- **Ranges.** Every value is a uniform draw. The validation columns all lie in [78, 95); the
  main columns lie in [82, 90), [80, 91), [82, 95) and [84, 93).
- **Order.** One stream, drawn in order: the validation dataset first (draws 1–200, column by
  column, each column filled N1 fold 1 to AWAKE fold 10), then 555 draws not found in the paper,
  then the main dataset (draws 756–955) in the same column order.
- **Precision.** The table prints each value to 8 decimals (10 significant digits), except the
  two Delta-Alpha (RDI > 15) columns, printed to 7; trailing zeros are dropped. Every printed
  digit agrees with the generated value.
- **No derived columns.** Table S2 has no other columns.
- **No disclosure.** The paper does not say that any accuracy was simulated or generated. The
  only sentence on randomisation is "a retrospective unrandomized case–control study design was
  used" ("2.1. Study Participants").

Run and check it with the steps under "How to reproduce".

## Published vs generated values

"Published" is the cell as printed in Table S2; "generated" is the program's value printed at
the same precision. All 400 pairs are identical; `compare.csv` has the unrounded generated
values and the differences.

**Main dataset** (first three and last two rows; `compare.csv` has all 50)

<table>
  <thead>
    <tr><th rowspan="2">Stage</th><th rowspan="2">Fold</th><th colspan="2">Delta-Alpha (RDI < 15)</th><th colspan="2">Delta-Alpha (RDI > 15)</th><th colspan="2">Theta-Gamma (RDI < 15)</th><th colspan="2">Theta-Gamma (RDI > 15)</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>N1</td><td align="center">1</td><td align="right">82.49636177</td><td align="right">82.49636177</td><td align="right">87.0478972</td><td align="right">87.0478972</td><td align="right">88.33884908</td><td align="right">88.33884908</td><td align="right">90.1568646</td><td align="right">90.1568646</td></tr>
    <tr><td>N1</td><td align="center">2</td><td align="right">84.38595178</td><td align="right">84.38595178</td><td align="right">83.6169564</td><td align="right">83.6169564</td><td align="right">91.99645743</td><td align="right">91.99645743</td><td align="right">87.62149499</td><td align="right">87.62149499</td></tr>
    <tr><td>N1</td><td align="center">3</td><td align="right">82.37081012</td><td align="right">82.37081012</td><td align="right">87.1919322</td><td align="right">87.1919322</td><td align="right">87.14808769</td><td align="right">87.14808769</td><td align="right">92.84551681</td><td align="right">92.84551681</td></tr>
    <tr><td colspan="10" align="center">(44 rows)</td></tr>
    <tr><td>AWAKE</td><td align="center">9</td><td align="right">82.88282785</td><td align="right">82.88282785</td><td align="right">82.9279672</td><td align="right">82.9279672</td><td align="right">87.15839114</td><td align="right">87.15839114</td><td align="right">88.64902388</td><td align="right">88.64902388</td></tr>
    <tr><td>AWAKE</td><td align="center">10</td><td align="right">82.93994282</td><td align="right">82.93994282</td><td align="right">88.7761329</td><td align="right">88.7761329</td><td align="right">82.961932</td><td align="right">82.961932</td><td align="right">90.32432076</td><td align="right">90.32432076</td></tr>
  </tbody>
</table>

**Validation dataset** (first three and last two rows; `compare.csv` has all 50)

<table>
  <thead>
    <tr><th rowspan="2">Stage</th><th rowspan="2">Fold</th><th colspan="2">Delta-Alpha (RDI < 15)</th><th colspan="2">Delta-Alpha (RDI > 15)</th><th colspan="2">Theta-Gamma (RDI < 15)</th><th colspan="2">Theta-Gamma (RDI > 15)</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>N1</td><td align="center">1</td><td align="right">91.85030267</td><td align="right">91.85030267</td><td align="right">82.6924263</td><td align="right">82.6924263</td><td align="right">80.75709924</td><td align="right">80.75709924</td><td align="right">85.09354017</td><td align="right">85.09354017</td></tr>
    <tr><td>N1</td><td align="center">2</td><td align="right">93.39846293</td><td align="right">93.39846293</td><td align="right">89.5549455</td><td align="right">89.5549455</td><td align="right">91.50283719</td><td align="right">91.50283719</td><td align="right">78.84412532</td><td align="right">78.84412532</td></tr>
    <tr><td>N1</td><td align="center">3</td><td align="right">80.15877588</td><td align="right">80.15877588</td><td align="right">89.1366661</td><td align="right">89.1366661</td><td align="right">83.29065571</td><td align="right">83.29065571</td><td align="right">93.34617387</td><td align="right">93.34617387</td></tr>
    <tr><td colspan="10" align="center">(44 rows)</td></tr>
    <tr><td>AWAKE</td><td align="center">9</td><td align="right">90.05920212</td><td align="right">90.05920212</td><td align="right">78.2023352</td><td align="right">78.2023352</td><td align="right">81.1264324</td><td align="right">81.1264324</td><td align="right">91.89967104</td><td align="right">91.89967104</td></tr>
    <tr><td>AWAKE</td><td align="center">10</td><td align="right">90.82967359</td><td align="right">90.82967359</td><td align="right">83.731085</td><td align="right">83.731085</td><td align="right">82.07919294</td><td align="right">82.07919294</td><td align="right">91.51213409</td><td align="right">91.51213409</td></tr>
  </tbody>
</table>

## Figure 4 compared with Supplementary Table S2

Figure 4 is a raster image (page 8 of the article PDF) with two bar charts, one per dataset.
Each sleep stage has four groups of 10 bars, one bar per fold. `make_overlays.py` reads each
bar's top from the image, converts it with the panel's own 0 and 100 tick marks, and pairs it
with the Table S2 cell of the same dataset, stage, column and fold (`figure4_bars.csv`).

| panel | bars | Table S2 values (reproduced) | within ±0.5 points, bar-centre reading | within ±0.5 points, nearest pixel column | median bar − table |
|---|---|---|---|---|---|
| Main dataset | 200 | 200 (200) | 194 | 200 | -0.09 |
| Validation dataset | 200 | 200 (200) | 190 | 200 | -0.20 |

- **Main dataset.** The panel plots the Table S2 main values in table order. The bar-centre
  reading puts 194 of 200 bars within ±0.5 accuracy points (about 2.3 image pixels); the
  nearest-column reading puts all 200 within it. The bars are about 3 pixels wide and not evenly
  spaced, so the bar-centre reading of the other 6 picks up a neighbouring bar (`figure4_bars.csv`
  lists them); in the overlay each of their red dashes sits on a bar top.
- **Validation dataset.** The same, with 190 of 200 (bar-centre) and 200 of 200 (nearest
  column).
- The bars read on average 0.09 (main) and 0.20 (validation) points below the table values,
  less than one image pixel.

## Figure overlays

Each image shows the published panel, then the same panel with a red dash at the height of every
Table S2 value (all reproduced by the generator), drawn across the bar of its fold.

![Fig. 4 (main dataset): published, and with the Supplementary Table S2 values drawn on top](overlays/figure_4_main_overlay.png)

Fig. 4 of Gouveris et al. 2022 (CC BY 4.0), with the Supplementary Table S2 values drawn on top.

![Fig. 4 (validation dataset): published, and with the Supplementary Table S2 values drawn on top](overlays/figure_4_validation_overlay.png)

Fig. 4 of Gouveris et al. 2022 (CC BY 4.0), with the Supplementary Table S2 values drawn on top.

## Supporting observations (`python checks.py`)

1. **Printed precision.** Six columns print 8 decimals and the two Delta-Alpha (RDI > 15)
   columns print 7; 3 to 9 cells per column print fewer because trailing zeros are dropped.
2. **Ranges.** Every column lies inside its recipe's interval. Main minima are 82.08, 80.95,
   82.10 and 84.22; validation minima are 78.54, 78.20, 78.08 and 78.26.
3. **The Results text.**
   - Main: "higher than 80%" holds (smallest value 80.9486) and the largest value, 94.8432, is
     the awake theta–gamma (RDI < 15) fold 6, matching "reaching up to 94%".
   - Validation: "with all classification accuracy above 80%" does not hold for Table S2:
     22 of the 200 validation values are at or below 80 (smallest 78.0788), as the recipe's
     lower bound of 78 allows.
4. **Table S3.** The diagonals of the normalized confusion matrices in Supplementary Table S3
   (proportion of each stage classified correctly; transcribed in `table_s3_diagonals.csv`) do
   not track the Table S2 fold means: 3 of 40 pairs agree at the printed two decimals, the median
   difference is 0.026 and the largest 0.092. Table S3 is a five-class confusion matrix, so it
   need not equal the per-stage accuracies; it is listed here because both describe the same SVM
   analysis.
5. **Figure 4.** The counts in the table above.
6. **Stream layout.** The validation columns come first in the stream (draws 1–200) and the main
   columns last (756–955); draws 201–755 are not used by any Table S2 cell.

## Not explained

(The screen's replay kit, under "Generator details", lists 17 blocks and 614 values. Blocks
F1B1–F1B8 are the eight columns of Table S2; F1B9–F1B17 are the same cells read a second time
from the PDF's interleaved text, so the kit's 614 values are the 400 cells of this repository.)

- **Draws 201–755.** 555 draws between the two datasets are used by no Table S2 cell, and no
  other value in the paper was tied to them. The paper's other tables (Table 1, demographics;
  Supplementary Table S1, means ± SD at two decimals and p-values) are too short or too coarsely
  printed to test against a stream. The draws may have been used for something unpublished, or
  for values shown only in figures.
- **Figure 5** ("SVM prediction of RDI and ESS", "A group of 10 dots in each set represents the
  accuracy obtained for 10-fold cross-validation") gives its values only as dots in a raster
  image, with no table; they were not tested.
- **Supplementary Table S1** (means ± SD and t-test p-values of the modulation indices) and
  Figures 2, 3, 6 and 7 cannot be tested without per-patient values, which are not published.

## Open checks

- Read the Figure 5 dots from the image and test whether they come from draws 201–755 of the
  same stream.
- Ask the authors for the SVM outputs behind Table S2 and Figure 4.
- The 2017 paper listed under "Related reproductions" shares two authors and the same seed;
  compare the two analyses' code if it becomes available.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, supplementary
  PDF, 2026-12-16).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## Related reproductions

- [Front-Aging-Neurosci-2017-PMC5646353-10.3389--fnagi.2017.00304-eeg-directed-coherence](https://github.com/Metascience-Observatory-Reproductions/Front-Aging-Neurosci-2017-PMC5646353-10.3389--fnagi.2017.00304-eeg-directed-coherence):
  Michels L., Muthuraman M., Anwar A. R., et al. "Changes of Functional and Directed Resting-State
  Connectivity Are Associated with Neuronal Oscillations, ApoE Genotype and Amyloid Deposition in
  Mild Cognitive Impairment." *Frontiers in Aging Neuroscience* 2017; 9: 304. Shared authors:
  Muthuraman Muthuraman (Department of Neurology, University Medical Center Mainz, in both) and
  Abdul Rauf Anwar. There, the 46 t-values of Table 3 are reproduced by the same MATLAB default
  stream (seed 5489) as `-7.1 - 7.2*rand`.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `82 + 8 * np.random.random_sample(805)` | `rng('default')`, then `82 + 8 * rand(805, 1)` | 755–804 | 50 of 50 |
| F1B2 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `80 + 11 * np.random.random_sample(855)` | `rng('default')`, then `80 + 11 * rand(855, 1)` | 805–854 | 50 of 50 |
| F1B3 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `82 + 13 * np.random.random_sample(905)` | `rng('default')`, then `82 + 13 * rand(905, 1)` | 855–904 | 50 of 50 |
| F1B4 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `84 + 9 * np.random.random_sample(955)` | `rng('default')`, then `84 + 9 * rand(955, 1)` | 905–954 | 50 of 50 |
| F1B5 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(50)` | `rng('default')`, then `78 + 17 * rand(50, 1)` | 0–49 | 50 of 50 |
| F1B6 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(100)` | `rng('default')`, then `78 + 17 * rand(100, 1)` | 50–99 | 50 of 50 |
| F1B7 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(150)` | `rng('default')`, then `78 + 17 * rand(150, 1)` | 100–149 | 50 of 50 |
| F1B8 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(200)` | `rng('default')`, then `78 + 17 * rand(200, 1)` | 150–199 | 50 of 50 |
| F1B9 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `80 + 11 * np.random.random_sample(855)` | `rng('default')`, then `80 + 11 * rand(855, 1)` | 805–854 | 50 of 50 |
| F1B10 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(140)` | `rng('default')`, then `78 + 17 * rand(140, 1)` | 106–139 | 34 of 34 |
| F1B11 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `82 + 13 * np.random.random_sample(887)` | `rng('default')`, then `82 + 13 * rand(887, 1)` | 855–886 | 32 of 32 |
| F1B12 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `84 + 9 * np.random.random_sample(937)` | `rng('default')`, then `84 + 9 * rand(937, 1)` | 905–936 | 32 of 32 |
| F1B13 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `84 + 9 * np.random.random_sample(955)` | `rng('default')`, then `84 + 9 * rand(955, 1)` | 938–954 | 17 of 17 |
| F1B14 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `82 + 13 * np.random.random_sample(904)` | `rng('default')`, then `82 + 13 * rand(904, 1)` | 888–903 | 16 of 16 |
| F1B15 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(91)` | `rng('default')`, then `78 + 17 * rand(91, 1)` | 76–90 | 15 of 15 |
| F1B16 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(59)` | `rng('default')`, then `78 + 17 * rand(59, 1)` | 50–58 | 9 of 9 |
| F1B17 | Table S2 (biology-1639525-supplementary.pdf) | `np.random.seed(5489)`, then `78 + 17 * np.random.random_sample(150)` | `rng('default')`, then `78 + 17 * rand(150, 1)` | 141–149 | 9 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this description |
| `table_s2_accuracies.csv` | Supplementary Table S2, all 400 cells as printed |
| `table_s3_diagonals.csv` | the diagonals of the eight confusion matrices in Supplementary Table S3 |
| `transcribe_table_s2.py` | writes `table_s2_accuracies.csv` from the supplementary PDF (in `sources/`) |
| `replay.py` | regenerates Table S2 with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB or GNU Octave (Octave loads the seed-5489 state) |
| `compare.csv` | published, generated (exact) and diff for every cell |
| `checks.py` | checks that need no generator: precision, ranges, the Results text, Table S3, Figure 4 counts |
| `make_overlays.py` | reads the Figure 4 bars from the article PDF (in `sources/`), writes `figure4_bars.csv`, `figure_comparison.csv` and `overlays/` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure4_bars.csv`, `figure_comparison.csv` | every Figure 4 bar read against its Table S2 value; counts per panel |
| `overlays/` | Figure 4 with the Table S2 values drawn on top, one image per panel |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research was supported by Collaborative Research Center TW-128 funded by the German research foundation, DFG-MU 4354/1-1 and received funding by the German Federal Ministry of Economic Affairs and Energy (WIPANO-03THW13K05)."
