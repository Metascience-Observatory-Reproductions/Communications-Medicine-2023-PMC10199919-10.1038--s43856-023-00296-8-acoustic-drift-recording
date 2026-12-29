"""Draw the Figure3d sheet of Supplementary Data 1 on the published Fig. 3d, and measure
how closely the three plotted curves follow the sheet.

Fig. 3d is a raster image inside the article PDF (page 7). The axes are calibrated from the
panel's own tick marks (constants below); nothing is fitted to the data. Writes
overlays/figure_3d_overlay.png and figure_comparison.csv.

Needs sources/10.1038--s43856-023-00296-8.pdf (PMC Open Access copy of the article).
"""
import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s43856-023-00296-8.pdf"
OUT = HERE / "overlays"

# --- calibration, in pixels of the embedded Fig. 3 image (1500 x 2154 px) -------------------
# x ticks of panel d: '0' at column 902.5 and '600' at column 1470.0 (tick-mark centres)
X0_PX, X600_PX = 902.5, 1470.0
# y ticks (log axis): '10^-2' at row 1312.5 and '10^6' at row 874.5 (tick-mark centres)
YM2_PX, Y6_PX = 1312.5, 874.5
# plot frame of panel d (inside the axes lines), used to look for the curves
FRAME = dict(left=905, right=1467, top=878, bottom=1310)
LEGEND_BOTTOM = 1035          # rows above this hold the legend box
CROP = (760, 730, 1500, 1405)  # left, top, right, bottom of the panel-d crop (axes labels included)
TOL_PX = 4.0                   # agreement tolerance: 4 px = 0.073 decade on the y axis

# line colours of the published panel (matplotlib defaults)
COLOURS = {"original (cm)": (31, 119, 180), "after BLE time sync (cm)": (255, 127, 14),
           "after postprocessing (cm)": (44, 160, 44)}


def x_px(t):
    return X0_PX + (X600_PX - X0_PX) * np.asarray(t) / 600.0


def y_px(v):
    v = np.clip(np.asarray(v, float), 1e-2, None)       # 0 and values below 10^-2 sit on the axis
    return YM2_PX + (Y6_PX - YM2_PX) * (np.log10(v) + 2) / 8.0


def fig3_image():
    doc = fitz.open(PDF)
    for page in doc:
        if "Benchmark results" in page.get_text():
            xref = max(page.get_images(), key=lambda im: im[2] * im[3])[0]
            pix = fitz.Pixmap(doc, xref)
            img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
            return img[:, :, :3].copy()
    raise SystemExit("Fig. 3 not found in the PDF")


def colour_mask(img, rgb, tol=60):
    d = np.abs(img.astype(int) - np.array(rgb)).sum(axis=2)
    return d < tol


def main():
    img = fig3_image()
    rows = list(csv.DictReader(open(HERE / "PMC10199919-supplementary-data-1-figure3d.csv")))
    t = np.array([float(r["time (s)"]) for r in rows])
    cols = {c: np.array([float(r[c]) for r in rows]) for c in COLOURS}
    comp = list(csv.DictReader(open(HERE / "compare.csv")))
    reproduced = {c: sum(round(float(r[f"{c}_generated"]), 3) == float(r[f"{c}_published"])
                         for r in comp) for c in COLOURS}

    # --- agreement: compare each published curve with the sheet, pixel column by column ----
    xs = np.arange(FRAME["left"], FRAME["right"] + 1)
    tcol = (xs - X0_PX) / (X600_PX - X0_PX) * 600.0
    results = []
    for c, rgb in COLOURS.items():
        m = colour_mask(img, rgb)
        diffs = []
        for x, tc in zip(xs, tcol):
            ys = np.where(m[LEGEND_BOTTOM:FRAME["bottom"], x])[0] + LEGEND_BOTTOM
            per_px = 600.0 / (X600_PX - X0_PX)              # seconds per pixel column
            sel = np.abs(t - tc) <= 0.5 * per_px + 1e-9
            if len(ys) == 0 or not sel.any():
                continue
            if c == "after postprocessing (cm)":
                # noisy trace: compare the top edge of the green band with the sheet's maximum
                # over this column and its neighbours (+-1.5 columns, = the drawn line width),
                # because the line segments joining neighbouring points also reach this column
                wide = np.abs(t - tc) <= 1.5 * per_px + 1e-9
                diffs.append(float(y_px(cols[c][wide].max()) - ys.min()))
            else:
                diffs.append(float(y_px(np.median(cols[c][sel])) - np.median(ys)))
        diffs = np.array(diffs)
        results.append({
            "panel": "3d", "curve": c.replace(" (cm)", ""),
            "sheet_cells": len(t), "cells_reproduced": reproduced[c],
            "pixel_columns_compared": len(diffs),
            "median_offset_px": round(float(np.median(diffs)), 2),
            "max_abs_offset_px": round(float(np.abs(diffs).max()), 2),
            "columns_within_tol": int((np.abs(diffs) <= TOL_PX).sum()),
            "tolerance": "%.0f px (%.3f decade)" % (TOL_PX, TOL_PX / ((YM2_PX - Y6_PX) / 8)),
        })
    # dips: pixel columns where the sheet falls below 10^-2 cm (drawn on the axis) and where
    # the published green trace reaches the bottom axis (lowest 11 px, i.e. below ~0.016 cm)
    green = colour_mask(img, COLOURS["after postprocessing (cm)"])
    per_px = 600.0 / (X600_PX - X0_PX)
    n_cols = file_dips = both = fig_dips = 0
    for x, tc in zip(xs, tcol):
        sel = np.abs(t - tc) <= 0.5 * per_px + 1e-9
        if not sel.any():
            continue
        n_cols += 1
        fd = cols["after postprocessing (cm)"][sel].min() < 0.01
        gd = green[FRAME["bottom"] - 10:FRAME["bottom"] + 1, x].any()
        file_dips += fd
        fig_dips += gd
        both += fd and gd
    results.append({
        "panel": "3d", "curve": "after postprocessing, dips below 10^-2 cm",
        "sheet_cells": len(t), "cells_reproduced": reproduced["after postprocessing (cm)"],
        "pixel_columns_compared": file_dips, "median_offset_px": "",
        "max_abs_offset_px": "", "columns_within_tol": both,
        "tolerance": "green trace in the lowest 11 px (%d of %d columns have it there)"
                     % (fig_dips, n_cols),
    })
    with open(HERE / "figure_comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(results)
    for r in results[:3]:
        print("Fig. 3d %-24s %d of %d pixel columns within %s (median offset %+.2f px)"
              % (r["curve"], r["columns_within_tol"], r["pixel_columns_compared"],
                 r["tolerance"], r["median_offset_px"]))
    print("Fig. 3d postprocessing dips: the sheet is below 10^-2 cm in %d pixel columns; the "
          "published trace reaches the axis in %d of them" % (file_dips, both))

    # --- overlay image -------------------------------------------------------------------
    l, tp, rt, b = CROP
    crop = img[tp:b, l:rt]
    h, w = crop.shape[:2]
    scale = 6 / (1500 / 360.0)                    # ~6 px per PDF point (image is 360 pt wide)
    fig, axes = plt.subplots(1, 2, figsize=(2 * w * scale / 100, h * scale / 100 + 3.0), dpi=100)
    for ax in axes:
        ax.imshow(crop, extent=(l, rt, b, tp))
        ax.set_xlim(l, rt)
        ax.set_ylim(b, tp)
        ax.axis("off")
    axes[0].set_title("Fig. 3d as published", fontsize=22)
    ax = axes[1]
    styles = {"original (cm)": dict(lw=1.0, ls=(0, (4, 2))),
              "after BLE time sync (cm)": dict(lw=1.0, ls=(0, (4, 1, 1, 1))),
              "after postprocessing (cm)": dict(lw=0.35, ls="-")}
    for c, st in styles.items():
        ax.plot(x_px(t), y_px(cols[c]), color="red", alpha=0.9, **st,
                label="sheet: %s (%d of %d cells reproduced)" % (c.replace(" (cm)", ""),
                                                                 reproduced[c], len(t)))
    handles, labels = ax.get_legend_handles_labels()
    leg = fig.legend(handles, labels, loc="lower right", fontsize=18, ncol=1, framealpha=1.0)
    for line in leg.get_lines():
        line.set_linewidth(2.5)
    within = sum(r["columns_within_tol"] for r in results[:3])
    total = sum(r["pixel_columns_compared"] for r in results[:3])
    ax.set_title("Fig. 3d with the Supplementary Data 1 values in red:\n%d of %d pixel columns of "
                 "the three curves\nlie within %.0f px (%.2f decade) of the sheet"
                 % (within, total, TOL_PX, TOL_PX / ((YM2_PX - Y6_PX) / 8)), fontsize=20)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.82, bottom=0.16, wspace=0.03)
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / "figure_3d_overlay.png", dpi=100)
    print("wrote overlays/figure_3d_overlay.png")


if __name__ == "__main__":
    main()
