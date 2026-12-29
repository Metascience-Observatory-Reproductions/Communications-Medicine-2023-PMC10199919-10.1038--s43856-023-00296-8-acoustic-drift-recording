# Reproducing data in "A Low-power wearable acoustic device for accurate invasive arterial pressure monitoring" with a random number generator

**Summary**

- Sheet `Figure3d` of Supplementary Data 1, the source data of Fig. 3d (drift of a stationary device over 10 minutes), has 5,999 rows and three value columns. All 17,997 values equal the output of one short NumPy program seeded with `np.random.seed(10)`: two columns come from its random draws and the third from a fixed formula.
- 'after postprocessing (cm)' is |jump level + 0.1 × normal draw|, with one draw per row in order. The jump times in 'after BLE time sync (cm)' are where two arrays of uniform draws exceed 0.993 and 0.995. 'original (cm)' is a smooth formula with no scatter (0.2 t + 0.00312 t² up to 96 s, then its tangent line).
- The paper presents the panel as a measurement: "Figure 3d shows the drift when the wearable device is stationary for 10 min." It does not say the values were simulated.
- The published Fig. 3d plots these values: 1,321 of 1,341 pixel columns of the three curves lie within 4 px (0.07 decade) of the sheet. The sheet's 'original' column reaches 450.59 cm. The text says the drift "can be as high as 100 cm over 10 min".

## Paper

Maruchi Kim, Anran Wang, Srdjan Jelacic, Andrew Bowdle, Shyamnath Gollakota, Kelly Michaelsen. "A Low-power wearable acoustic device for accurate invasive arterial pressure monitoring". *Communications Medicine* 3, 70 (2023). DOI: [10.1038/s43856-023-00296-8](https://doi.org/10.1038/s43856-023-00296-8). Europe PMC: [PMC10199919](https://europepmc.org/article/PMC/PMC10199919).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open Supplementary Data 1 of the article, `43856_2023_296_MOESM1_ESM.xlsx`, from the article page ([doi.org/10.1038/s43856-023-00296-8](https://doi.org/10.1038/s43856-023-00296-8), "Supplementary information") or from Europe PMC ([PMC10199919](https://europepmc.org/article/PMC/PMC10199919), "Supplementary data"). Go to sheet `Figure3d`, columns A-D, rows 2-6000: `time (s)`, `original (cm)`, `after BLE time sync (cm)`, `after postprocessing (cm)`. `PMC10199919-supplementary-data-1-figure3d.csv` in this repository is a transcription of those cells, with the sheet row number in its first column, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Communications-Medicine-2023-PMC10199919-10.1038--s43856-023-00296-8-acoustic-drift-recording.git
   cd Communications-Medicine-2023-PMC10199919-10.1038--s43856-023-00296-8-acoustic-drift-recording
   ```
3. **Install.** You need Python 3. The replay uses NumPy's legacy `RandomState` generator (what `np.random.seed` sets), whose stream has not changed between NumPy versions.
   ```
   pip install -r requirements.txt
   ```
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Sheet Figure3d, Supplementary Data 1: 5999 rows, times 0.0-599.9 s
   time column on the 0.1 s grid: 5999 of 5999; series points absent from the sheet: 5971 (t = 597.1 s)
   jumps: 32 up (+0.06), 35 down (-0.07) in the 6000-point series
   same jump times for any threshold in (0.99298, 0.99342) up and (0.99494, 0.99513) down
     original (cm)                5999 of 5999 cells reproduced
     after BLE time sync (cm)     5999 of 5999 cells reproduced
     after postprocessing (cm)    5999 of 5999 cells reproduced
   17997 of 17997 cells reproduced (3 columns x 5999 rows).
   ```
   Success means the last line reads `17997 of 17997 cells reproduced` and the exit status is 0. It also writes `compare.csv`, with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a plain Python session:
   ```python
   import numpy as np
   np.random.seed(10)
   up = np.random.rand(6000) > 0.993           # up-jump times
   down = np.random.rand(6000) > 0.995         # down-jump times
   level = np.cumsum(0.06 * up - 0.07 * down)  # jump levels, cm
   post = np.abs(level + np.random.normal(0, 0.1, 6000))
   print([round(float(x), 3) for x in post[:5]])
   print(round(float(post[4772]), 3))
   ```
   It prints `[0.121, 0.048, 0.067, 0.132, 0.04]` and `0.829`. These equal sheet `Figure3d`, column D ('after postprocessing (cm)'): D2 = 0.121, D3 = 0.048, D4 = 0.067, D5 = 0.132, D6 = 0.04 and D4774 = 0.829 (t = 477.2 s).

## Dataset

Supplementary Data 1 is the source-data workbook, one sheet per figure panel. Sheet `Figure3d` has a time column (0.0 to 599.9 s in 0.1 s steps) and one column per curve of Fig. 3d. The paper says:

- Results: "Figure 3d shows the drift when the wearable device is stationary for 10 min. Two drift reduction algorithms were applied as described in the methods section. The plot shows that without any of the algorithms, the drift in the location estimation can be as high as 100 cm over 10 min. The plot also shows that drift is reduced after the Bluetooth time synchronization algorithm and even further reduced to the sub-centimeter level after applying the postprocessing method."
- Fig. 3 legend: "d The long-term accumulated drift before and after the two correction methods."
- Methods (Post-processing algorithm): "We split the 5-minute data into 30-s chunks, and calculated the residual square sum after a linear regression using each 30-s chunk. We sorted these residual values, chose the lower half of them, and calculated the mean slope of the corresponding linear regression results."
- Data availability: "Source data for the figures are available as Supplementary Data 1."
- Description of Additional Supplementary Files (MOESM2): "This contains all the data used to generate the figures. Each tab in the excel spreadsheet contains the data for a different figure."

The article does not mention simulation, synthetic data or a seed. Its only "random" sentences concern the noise term N(t) in the signal model and the "random pattern" in which the bed was raised in clinical testing. The code the article links (github.com/uw-x/bp-calibration: firmware and three Python scripts) contains no random-number calls.

## Finding

```python
import numpy as np

np.random.seed(10)
t = np.arange(0, 600, 0.1)                        # 6000 time points, 0.0-599.9 s

# column 'original (cm)': a smooth curve, no random draws
original = np.where(t <= 96, 0.2 * t + 0.00312 * t ** 2,
                    47.95392 + 0.79904 * (t - 96))

# column 'after BLE time sync (cm)': 0.023 cm per second plus random jumps
up = np.random.rand(6000) > 0.993                 # uniform draws 0-5999
down = np.random.rand(6000) > 0.995               # uniform draws 6000-11999
level = np.cumsum(0.06 * up - 0.07 * down)        # +0.06 cm and -0.07 cm jumps
ble = 0.023 * t + level

# column 'after postprocessing (cm)': the jump levels plus normal noise, made positive
post = np.abs(level + np.random.normal(0, 0.1, 6000))   # normal draws 0-5999

# the sheet: three decimals; the point at t = 597.1 s (index 5971) is not in it
with open("figure3d_generated.csv", "w") as f:
    f.write("time (s),original (cm),after BLE time sync (cm),after postprocessing (cm)\n")
    for i in range(6000):
        if i == 5971:
            continue
        f.write("%s,%s,%s,%s\n" % (round(float(t[i]), 1), round(float(original[i]), 3),
                                   round(float(ble[i]), 3), round(float(post[i]), 3)))
```

- **'after postprocessing (cm)'** (5,999 cells): each cell holds one normal draw with SD 0.1 cm, in row order, around a step level that starts at 0 and moves by +0.06 or −0.07 cm. Negative sums are printed as positive (`abs`).
- **'after BLE time sync (cm)'** (5,999 cells): a straight line of 0.023 cm/s plus the same step levels. The steps sit where the first array of 6,000 uniform draws exceeds 0.993 (32 up-jumps of +0.06 cm) and the second exceeds 0.995 (35 down-jumps of −0.07 cm). The two derived columns use the unrounded levels.
- **'original (cm)'** (5,999 cells): no draws. It is a quadratic up to 96 s and then its tangent line, with no scatter (check 2).
- **Rounding:** three decimals with Python's `round()`, which rounds the stored binary value exactly. `np.round` gives a different last digit at some half-way cases.
- **Missing point:** the program makes 6,000 points. The sheet has 5,999 and skips t = 597.1 s. The draws for the later rows shift by one accordingly.
- **Disclosure:** the paper does not say these values were simulated.

Run and check it as in "How to reproduce".

## Published vs generated values

Generated values are rounded to three decimals as printed. Rows 4772-4775 straddle a jump (row 4774). Rows 5972-5973 straddle the absent time point. All 5,999 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">time (s)</th><th colspan="2">original (cm)</th><th colspan="2">after BLE time sync (cm)</th><th colspan="2">after postprocessing (cm)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>2</td><td>0.0</td><td>0.0</td><td>0.000</td><td>0.0</td><td>0.000</td><td>0.121</td><td>0.121</td></tr>
<tr><td>3</td><td>0.1</td><td>0.02</td><td>0.020</td><td>0.002</td><td>0.002</td><td>0.048</td><td>0.048</td></tr>
<tr><td>4</td><td>0.2</td><td>0.04</td><td>0.040</td><td>0.005</td><td>0.005</td><td>0.067</td><td>0.067</td></tr>
<tr><td>5</td><td>0.3</td><td>0.06</td><td>0.060</td><td>0.007</td><td>0.007</td><td>0.132</td><td>0.132</td></tr>
<tr><td>6</td><td>0.4</td><td>0.08</td><td>0.080</td><td>0.009</td><td>0.009</td><td>0.04</td><td>0.040</td></tr>
<tr><td colspan="8">…</td></tr>
<tr><td>4772</td><td>477.0</td><td>352.388</td><td>352.388</td><td>10.221</td><td>10.221</td><td>0.702</td><td>0.702</td></tr>
<tr><td>4773</td><td>477.1</td><td>352.468</td><td>352.468</td><td>10.223</td><td>10.223</td><td>0.618</td><td>0.618</td></tr>
<tr><td>4774</td><td>477.2</td><td>352.548</td><td>352.548</td><td>10.286</td><td>10.286</td><td>0.829</td><td>0.829</td></tr>
<tr><td>4775</td><td>477.3</td><td>352.628</td><td>352.628</td><td>10.288</td><td>10.288</td><td>0.613</td><td>0.613</td></tr>
<tr><td colspan="8">…</td></tr>
<tr><td>5970</td><td>596.8</td><td>448.113</td><td>448.113</td><td>13.136</td><td>13.136</td><td>0.578</td><td>0.578</td></tr>
<tr><td>5971</td><td>596.9</td><td>448.193</td><td>448.193</td><td>13.139</td><td>13.139</td><td>0.542</td><td>0.542</td></tr>
<tr><td>5972</td><td>597.0</td><td>448.273</td><td>448.273</td><td>13.141</td><td>13.141</td><td>0.667</td><td>0.667</td></tr>
<tr><td>5973</td><td>597.2</td><td>448.433</td><td>448.433</td><td>13.146</td><td>13.146</td><td>0.488</td><td>0.488</td></tr>
<tr><td colspan="8">…</td></tr>
<tr><td>6000</td><td>599.9</td><td>450.59</td><td>450.590</td><td>13.268</td><td>13.268</td><td>0.628</td><td>0.628</td></tr>
</table>

## Figure 3 compared with the source data

Fig. 3d is a raster image in the article PDF with a logarithmic drift axis. `make_overlays.py` calibrates both axes from the panel's own tick marks (time 0 and 600 s; 10⁻² and 10⁶ cm) and draws every sheet value on the panel. For each pixel column (about 1.06 s) it compares the published curve's height with the sheet. For the noisy green trace it compares the top edge of the trace with the sheet's maximum over ±1.5 columns, the drawn line width.

| curve | sheet cells | pixel columns compared | within 4 px (0.073 decade) | median offset |
|---|---|---|---|---|
| original | 5,999 | 388 | 387 | +0.03 px |
| after BLE time sync | 5,999 | 390 | 390 | −0.38 px |
| after postprocessing | 5,999 | 563 | 544 | +0.76 px |
| after postprocessing, dips below 10⁻² cm | 5,999 | 44 | 44 reach the axis | |

- **original:** the published dashed blue curve follows the sheet, including its end value of about 4.5 × 10² cm.
- **after BLE time sync:** the published orange curve follows the sheet in every compared pixel column.
- **after postprocessing:** the published green trace has the sheet's envelope. The sheet falls below 10⁻² cm in 44 pixel columns, and the published trace reaches the axis in all 44. It also reaches the axis in 68 further columns.

## Figure overlays

Left: the panel as published. Right: the same panel with the sheet's three columns drawn in red, in the figure's own axis calibration. All of them are reproduced by `replay.py`.

![Fig. 3d: published, and with the Supplementary Data 1 values drawn on top](overlays/figure_3d_overlay.png)

Fig. 3d of Kim et al. 2023 (CC BY 4.0), with the Supplementary Data 1 values drawn on top.

## Supporting observations (`python checks.py`)

1. **Time grid.** 5,999 rows from 0.0 to 599.9 s in 0.1 s steps; the only gap is 597.0 → 597.2 s.
2. **'original' has no scatter.** All 5,999 cells equal round(0.2 t + 0.00312 t², 3) up to 96 s and the tangent line 47.95392 + 0.79904 (t − 96) after it. After 96.5 s every 0.1 s step is 0.079 or 0.080 cm (5,032 of 5,032).
3. **100 cm.** 'original' passes 100 cm at 161.2 s and reaches 450.59 cm at 599.9 s. The Results say the drift "can be as high as 100 cm over 10 min".
4. **'after BLE time sync' is a line with jumps.** Of 5,997 steps of 0.1 s, 5,930 are 0.002 or 0.003 cm (0.023 cm/s), 32 are +0.062/+0.063 cm and 35 are −0.067/−0.068 cm. There are no other step sizes.
5. **The postprocessing levels are the BLE jumps.** 'after BLE time sync' minus 0.023 t is a step function in 0.01 cm units. Its 67 steps fall on the 67 jump rows. 'after postprocessing' scatters around the absolute value of these levels with SD 0.100 cm where the level is above 0.4 cm.
6. **Sub-centimetre.** 'after postprocessing' runs from 0.000 (2 cells) to 1.096 cm (550.1 s), and 8 of 5,999 cells are 1 cm or more. The Results say the drift is reduced "to the sub-centimeter level".
7. **Fig. 3a-c titles.** The medians and 90th percentiles in the panel titles (0.93/3.31, 6.54/9.77, 5.98/10.27 cm) equal the absolute errors in sheets `Figure3a`-`Figure3c` (n = 20 each) under NumPy's `method="higher"` percentile (0.925/3.306, 6.537/9.771, 5.977/10.267).
8. **Transcription.** The screen's replay kit lists 4,749 claimed cells of column D, and none differs from this transcription.

## Not explained

- **Why t = 597.1 s is absent** from the sheet when the program's 6,000-point series includes it.
- **The meaning of the constants:** 0.2 cm/s and 0.00312 cm/s² with the switch to a straight line at 96 s ('original'), 0.023 cm/s ('after BLE time sync'), jump sizes +0.06/−0.07 cm and the thresholds 0.993 and 0.995. Any threshold between 0.99298 and 0.99342 (up) and between 0.99494 and 0.99513 (down) selects the same jump times. The round values are the simplest choice.
- **Other sheets.** The numeric columns of the workbook's other sheets (Figure3a-c, 3e, 3f, 4a, 4c, 6a, 6c) were screened with `rngdetect screen --deep` on the CPU (`screen/results/`), and gave no hits. Six of the nine files reached the 600 s limit in the deep pass. They were screened again without `--deep` (`screen/results_no_deep/`), with no hits. Sheets 3e and 3f gave no sequences long enough to test. These sheets are not explained by a generator, and no hit is not proof of measured data.

## Open checks

- Whether the authors hold a raw recording of the 10-minute stationary test.
- No earlier version (preprint, dissertation chapter) of this work was found or compared. The first author's dissertation was not searched.
- Panels other than Fig. 3d were not compared with their sheets, apart from the Fig. 3a-c titles (check 7).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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

## Technical notes

- **Stream bookkeeping.** `np.random.rand(6000)` twice uses 12,000 doubles. NumPy's legacy normal generator (polar Box-Muller) uses exactly 12,000 doubles for its first 9,362 normal draws (4,681 accepted pairs). So the program's normal draws 0-5,999 are draws 9,362-15,361 of a seed-10 normal stream counted from a fresh seed, which are the screen's coordinates. Sheet rows 2-5972 use draws 9,362-15,332, and rows 5973-6000 use draws 15,334-15,361. Draw 15,333 belongs to the absent t = 597.1 s. The screen's 40 kit blocks (draws 9,784-15,332) are the stretches between jumps that it could fit with a single mean.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.69 + -0.1 * np.random.standard_normal(14496)` | — | 14134–14495 | 362 of 362 |
| F1B2 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.35 + -0.1 * np.random.standard_normal(10947)` | — | 10638–10946 | 309 of 309 |
| F1B3 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.53 + -0.1 * np.random.standard_normal(13799)` | — | 13507–13798 | 292 of 292 |
| F1B4 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.77 + -0.1 * np.random.standard_normal(15108)` | — | 14824–15107 | 284 of 284 |
| F1B5 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.56 + -0.1 * np.random.standard_normal(13028)` | — | 12793–13027 | 235 of 235 |
| F1B6 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.3 + -0.1 * np.random.standard_normal(12177)` | — | 11952–12176 | 225 of 225 |
| F1B7 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.39 + -0.1 * np.random.standard_normal(12561)` | — | 12336–12560 | 225 of 225 |
| F1B8 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.63 + -0.1 * np.random.standard_normal(14676)` | — | 14496–14675 | 180 of 180 |
| F1B9 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.58 + -0.1 * np.random.standard_normal(13391)` | — | 13218–13390 | 173 of 173 |
| F1B10 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.75 + -0.1 * np.random.standard_normal(14134)` | — | 13963–14133 | 171 of 171 |
| F1B11 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.36 + -0.1 * np.random.standard_normal(11195)` | — | 11031–11194 | 164 of 164 |
| F1B12 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.59 + -0.1 * np.random.standard_normal(15333)` | — | 15170–15332 | 163 of 163 |
| F1B13 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.7 + -0.1 * np.random.standard_normal(14824)` | — | 14676–14823 | 148 of 148 |
| F1B14 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.29 + -0.1 * np.random.standard_normal(11839)` | — | 11698–11838 | 141 of 141 |
| F1B15 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.44 + -0.1 * np.random.standard_normal(12331)` | — | 12211–12330 | 120 of 120 |
| F1B16 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.2 + -0.1 * np.random.standard_normal(10444)` | — | 10329–10443 | 115 of 115 |
| F1B17 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.32 + -0.1 * np.random.standard_normal(11374)` | — | 11260–11373 | 114 of 114 |
| F1B18 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.36 + -0.1 * np.random.standard_normal(11952)` | — | 11839–11951 | 113 of 113 |
| F1B19 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.22 + -0.1 * np.random.standard_normal(10048)` | — | 9939–10047 | 109 of 109 |
| F1B20 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.51 + -0.1 * np.random.standard_normal(13218)` | — | 13117–13217 | 101 of 101 |
| F1B21 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.46 + -0.1 * np.random.standard_normal(13507)` | — | 13416–13506 | 91 of 91 |
| F1B22 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.42 + -0.1 * np.random.standard_normal(11031)` | — | 10947–11030 | 84 of 84 |
| F1B23 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.61 + -0.1 * np.random.standard_normal(12745)` | — | 12666–12744 | 79 of 79 |
| F1B24 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.6 + -0.1 * np.random.standard_normal(13869)` | — | 13799–13868 | 70 of 70 |
| F1B25 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.27 + -0.1 * np.random.standard_normal(10504)` | — | 10444–10503 | 60 of 60 |
| F1B26 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.27 + -0.1 * np.random.standard_normal(10556)` | — | 10505–10555 | 51 of 51 |
| F1B27 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.5 + -0.1 * np.random.standard_normal(13077)` | — | 13028–13076 | 49 of 49 |
| F1B28 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.65 + -0.1 * np.random.standard_normal(15170)` | — | 15121–15169 | 49 of 49 |
| F1B29 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.15 + -0.1 * np.random.standard_normal(9829)` | — | 9784–9828 | 45 of 45 |
| F1B30 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.68 + -0.1 * np.random.standard_normal(12790)` | — | 12745–12789 | 45 of 45 |
| F1B31 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.34 + -0.1 * np.random.standard_normal(10600)` | — | 10556–10599 | 44 of 44 |
| F1B32 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.53 + -0.1 * np.random.standard_normal(12621)` | — | 12577–12620 | 44 of 44 |
| F1B33 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.44 + -0.1 * np.random.standard_normal(13117)` | — | 13077–13116 | 40 of 40 |
| F1B34 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.74 + -0.1 * np.random.standard_normal(13929)` | — | 13889–13928 | 40 of 40 |
| F1B35 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.28 + -0.1 * np.random.standard_normal(10638)` | — | 10600–10637 | 38 of 38 |
| F1B36 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.2 + -0.1 * np.random.standard_normal(11473)` | — | 11436–11472 | 37 of 37 |
| F1B37 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.2 + -0.1 * np.random.standard_normal(11571)` | — | 11535–11570 | 36 of 36 |
| F1B38 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.15 + -0.1 * np.random.standard_normal(9934)` | — | 9899–9933 | 35 of 35 |
| F1B39 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.37 + -0.1 * np.random.standard_normal(12211)` | — | 12177–12210 | 34 of 34 |
| F1B40 | 43856_2023_296_MOESM1_ESM.xlsx [Figure3d] | `np.random.seed(10)`, then `0.68 + -0.1 * np.random.standard_normal(13963)` | — | 13929–13962 | 34 of 34 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this description |
| `PMC10199919-supplementary-data-1-figure3d.csv` | sheet `Figure3d` of Supplementary Data 1, transcribed, with sheet row numbers |
| `replay.py` | regenerates the sheet with NumPy and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated (unrounded) and difference for every cell |
| `checks.py` | checks that need no generator (column shapes, paper statements, Fig. 3a-c titles, transcription) |
| `make_overlays.py` | draws the sheet on the published Fig. 3d; writes `overlays/figure_3d_overlay.png` and `figure_comparison.csv` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | per-curve agreement between Fig. 3d and the sheet |
| `overlays/figure_3d_overlay.png` | Fig. 3d as published and with the sheet drawn on it |
| `screen/` | the other sheets of Supplementary Data 1 (`inputs/`) and the `rngdetect screen` output for them (`results/` with `--deep`, `results_no_deep/`) |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "Funding is provided by the Laura Cheney Professorship in Anesthesia Patient Safety (A.B.), Foundation for Anesthesia Education and Research (K.M.), the Washington Research Foundation (K.M.), Washington State Society of Anesthesiologists (K.M.) and Moore Inventor Fellow award #10617 (S.G.)."
