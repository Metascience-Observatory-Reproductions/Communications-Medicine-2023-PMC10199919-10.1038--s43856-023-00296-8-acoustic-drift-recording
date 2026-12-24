"""Consistency checks on sheet Figure3d of Supplementary Data 1 that need no random-number
generator: the shape of each column, the paper's statements about Fig. 3d, the Fig. 3a-c
panel titles, the transcription against the screen's replay kit, and the figure comparison
written by make_overlays.py.
"""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "PMC10199919-supplementary-data-1-figure3d.csv")))
sheet_row = np.array([int(r["sheet_row"]) for r in rows])
t = np.array([float(r["time (s)"]) for r in rows])
orig = np.array([float(r["original (cm)"]) for r in rows])
ble = np.array([float(r["after BLE time sync (cm)"]) for r in rows])
post = np.array([float(r["after postprocessing (cm)"]) for r in rows])
n = len(rows)
k = 0


def obs(text):
    global k
    k += 1
    print("%d. %s" % (k, text))


# 1. time grid
steps = np.round(np.diff(t), 3)
gaps = [(t[i], t[i + 1]) for i in np.where(steps != 0.1)[0]]
obs("Time column: %d rows from %.1f to %.1f s in 0.1 s steps; the only gap is %s "
    "(t = 597.1 s is absent)." % (n, t[0], t[-1], ", ".join("%.1f -> %.1f s" % g for g in gaps)))

# 2. 'original' is a smooth curve
q = np.where(t <= 96, 0.2 * t + 0.00312 * t ** 2, 47.95392 + 0.79904 * (t - 96))
same = sum(round(float(a), 3) == b for a, b in zip(q, orig))
d = np.round(np.diff(orig), 3)
late = d[(t[1:] > 96.5) & (np.round(np.diff(t), 3) == 0.1)]
obs("'original (cm)': %d of %d cells equal round(0.2 t + 0.00312 t^2, 3) up to t = 96 s and "
    "the tangent line 47.95392 + 0.79904 (t - 96) after it. After 96.5 s every 0.1 s step is "
    "0.079 or 0.080 cm (%d of %d steps); the column has no scatter."
    % (same, n, int(np.isin(late, [0.079, 0.08]).sum()), len(late)))

# 3. the text's '100 cm' and the column's maximum
first100 = t[np.argmax(orig > 100)]
obs("'original (cm)' reaches %.2f cm at %.1f s and passes 100 cm at %.1f s. Results: "
    "\"without any of the algorithms, the drift in the location estimation can be as high as "
    "100 cm over 10 min\"." % (orig.max(), t[np.argmax(orig)], first100))

# 4. 'after BLE time sync' = straight line plus jumps
d = np.round(np.diff(ble), 3)
ok = np.round(np.diff(t), 3) == 0.1
jumps_up = int(((d > 0.03) & ok).sum())
jumps_dn = int(((d < -0.03) & ok).sum())
small = d[ok & (np.abs(d) < 0.03)]
obs("'after BLE time sync (cm)': of %d steps of 0.1 s, %d are 0.002 or 0.003 cm (0.023 cm/s), "
    "%d are jumps of +0.062/+0.063 cm and %d of -0.067/-0.068 cm; there are no other steps."
    % (int(ok.sum()), int(np.isin(small, [0.002, 0.003]).sum()), jumps_up, jumps_dn))

# 5. 'after postprocessing' sits on the BLE column's jump levels
level = np.round(0.023 * t - ble, 2)        # the BLE column with its 0.023 cm/s line removed
chg = np.where(np.diff(level) != 0)[0] + 1
jump_rows = np.where(np.abs(d) > 0.03)[0] + 1
obs("'after BLE time sync' minus 0.023 t is a step function in 0.01 cm units with %d steps; "
    "they fall on the %d jump rows (same rows: %s). 'after postprocessing' scatters around the "
    "absolute value of these levels: mean |post - |level|| = %.3f cm, SD of (post - |level|) "
    "where the level is above 0.4 cm = %.3f cm."
    % (len(chg), len(jump_rows), bool(np.array_equal(chg, jump_rows)),
       float(np.mean(np.abs(post - np.abs(level)))),
       float(np.std((post - np.abs(level))[np.abs(level) > 0.4]))))

# 6. 'sub-centimeter'
obs("'after postprocessing (cm)': minimum %.3f (%d cells are 0), maximum %.3f cm at %.1f s; "
    "%d of %d cells are 1 cm or more. Results: \"even further reduced to the sub-centimeter "
    "level after applying the postprocessing method\"."
    % (post.min(), int((post == 0).sum()), post.max(), t[np.argmax(post)],
       int((post >= 1).sum()), n))

# 7. Fig. 3a-c titles from the other sheets (absolute errors)
titles = {"Figure3a": (0.93, 3.31), "Figure3b": (6.54, 9.77), "Figure3c": (5.98, 10.27)}
parts = []
for sheet, (med, p90) in titles.items():
    f = HERE / "screen" / "inputs" / ("%s.csv" % sheet)
    v = np.abs(np.array([float(r[0]) for r in list(csv.reader(open(f)))[1:] if r and r[0]]))
    m1 = np.percentile(v, 50, method="higher")
    m9 = np.percentile(v, 90, method="higher")
    parts.append("%s n = %d, median %.3f (title %.2f), 90th percentile %.3f (title %.2f)"
                 % (sheet, len(v), m1, med, m9, p90))
obs("Fig. 3a-c titles agree with sheets Figure3a-c (absolute values, NumPy "
    "percentile method 'higher'): " + "; ".join(parts) + ".")

# 8. transcription against the screen's replay kit
kit = HERE / "rngdetect_replay_kit" / "published_values.csv"
if kit.is_file():
    by_row = dict(zip(sheet_row, post))
    kv = list(csv.DictReader(open(kit)))
    claimed = [r for r in kv if r["claimed"] == "1"]
    diff = sum(abs(by_row[int(r["location"].split("D")[-1])] - float(r["published"])) > 1e-12
               for r in claimed)
    obs("The screen's replay kit lists %d claimed cells of column D (after postprocessing); "
        "%d differ from this transcription." % (len(claimed), diff))
else:
    obs("rngdetect_replay_kit/published_values.csv not present; transcription check skipped.")

# 9. figure comparison (make_overlays.py)
fc = HERE / "figure_comparison.csv"
if fc.is_file():
    parts = []
    for r in csv.DictReader(open(fc)):
        if r["median_offset_px"]:
            parts.append("%s: %s of %s pixel columns within %s (median offset %s px)"
                         % (r["curve"], r["columns_within_tol"], r["pixel_columns_compared"],
                            r["tolerance"], r["median_offset_px"]))
        else:
            parts.append("%s: the published trace reaches the axis in %s of the %s pixel "
                         "columns where the sheet does (%s)"
                         % (r["curve"], r["columns_within_tol"], r["pixel_columns_compared"],
                            r["tolerance"]))
    obs("Fig. 3d against the sheet (make_overlays.py): " + "; ".join(parts) + ".")
