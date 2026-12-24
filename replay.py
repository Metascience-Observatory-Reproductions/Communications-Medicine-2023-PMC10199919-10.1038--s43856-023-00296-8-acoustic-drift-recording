"""Regenerate sheet Figure3d of Supplementary Data 1 (Kim et al. 2023, Commun Med 3:70)
with NumPy's legacy RandomState seeded with 10, and compare every cell.

One program makes all three value columns for a 10-minute series of 6,000 time points
(0.0-599.9 s); the sheet has 5,999 of them (t = 597.1 s is absent). Values are rounded to
three decimals with Python's round(), which is how the sheet's values come out.

Writes compare.csv (published, generated = exact output before rounding, diff) and exits
non-zero unless every cell is reproduced.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC10199919-supplementary-data-1-figure3d.csv"
COLS = ["original (cm)", "after BLE time sync (cm)", "after postprocessing (cm)"]


def generate():
    np.random.seed(10)
    t = np.arange(0, 600, 0.1)                       # 6000 time points, 0.0-599.9 s
    # 'original': 0.2 t + 0.00312 t^2 up to 96 s, then the tangent line (slope 0.79904)
    original = np.where(t <= 96, 0.2 * t + 0.00312 * t ** 2, 47.95392 + 0.79904 * (t - 96))
    u1 = np.random.rand(6000)                        # uniform draws 0-5999
    u2 = np.random.rand(6000)                        # uniform draws 6000-11999
    up = u1 > 0.993
    down = u2 > 0.995
    steps = np.cumsum(0.06 * up - 0.07 * down)       # +0.06 / -0.07 cm jumps
    ble = 0.023 * t + steps                          # 'after BLE time sync'
    post = np.abs(steps + np.random.normal(0, 0.1, 6000))   # 'after postprocessing'
    return t, {"original (cm)": original, "after BLE time sync (cm)": ble,
               "after postprocessing (cm)": post}, (up, down), (u1, u2)


def main():
    t, gen, (up, down), (u1, u2) = generate()
    rows = list(csv.DictReader(open(DATA, newline="")))
    tindex = {round(float(x), 1): i for i, x in enumerate(t)}
    out, ok, total = [], {c: 0 for c in COLS}, len(rows)
    time_ok = 0
    for r in rows:
        ts = float(r["time (s)"])
        i = tindex.get(round(ts, 1))
        time_ok += i is not None and round(float(t[i]), 3) == ts
        rec = {"sheet_row": r["sheet_row"], "time (s)": r["time (s)"], "series_index": i}
        for c in COLS:
            pub = float(r[c])
            g = float(gen[c][i])
            d = pub - g
            rec[f"{c}_published"] = r[c]
            rec[f"{c}_generated"] = repr(g)
            rec[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
            ok[c] += round(g, 3) == pub
        out.append(rec)
    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    missing = sorted(set(range(len(t))) - {int(r["series_index"]) for r in out})
    print("Sheet Figure3d, Supplementary Data 1: %d rows, times %s-%s s"
          % (total, rows[0]["time (s)"], rows[-1]["time (s)"]))
    print("time column on the 0.1 s grid: %d of %d; series points absent from the sheet: %s"
          % (time_ok, total, ", ".join("%d (t = %.1f s)" % (k, t[k]) for k in missing)))
    print("jumps: %d up (+0.06), %d down (-0.07) in the 6000-point series"
          % (up.sum(), down.sum()))
    print("same jump times for any threshold in (%.5f, %.5f) up and (%.5f, %.5f) down"
          % (u1[~up].max(), u1[up].min(), u2[~down].max(), u2[down].min()))
    for c in COLS:
        print("  %-28s %d of %d cells reproduced" % (c, ok[c], total))
    n = sum(ok.values())
    print("%d of %d cells reproduced (3 columns x %d rows)." % (n, 3 * total, total))
    return 0 if n == 3 * total and time_ok == total else 1


if __name__ == "__main__":
    sys.exit(main())
