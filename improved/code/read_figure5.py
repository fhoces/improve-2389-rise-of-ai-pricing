"""Read the solid (model) lines of the published Figure 5 off its images.

Two published copies: the FRBSF working paper (May 2025, PDF page 44, images stored without loss) and the journal
article (PDF page 22, JPEG images). Neither PDF is in this repository.
  python3 code/read_figure5.py --wp <working paper PDF> --jme <article PDF>
Axes are found as the longest dark lines and calibrated on the tick marks; the line is the intensity-weighted centre
of the blue pixels in the image column of each point. Writes out/fig5_read_off.csv.
"""
import argparse
import io
import pathlib

import fitz  # PyMuPDF
import numpy as np
import pandas as pd
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
YEARS = list(range(2010, 2024))
# tick values printed on the axes of each panel
TICKS = {"a": (range(2010, 2025, 2), np.arange(6) * 0.1), "b": (range(2010, 2025, 2), np.arange(6) * 0.01),
         "c": (range(2010, 2025, 2), np.arange(6) * 0.005), "d": (range(0, 13, 2), np.arange(9) * 0.005)}


def groups(mask):
    """Centres of the runs of True in a 1-d mask."""
    idx = np.flatnonzero(mask)
    return [] if len(idx) == 0 else [g.mean() for g in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)]


def calibrate(img, panel, copy):
    """Fit pixel positions of the tick marks to their printed values."""
    dark = img.max(axis=2) < 175
    # the y axis is the longest dark column; its lowest tick is the zero line, where the x axis sits
    x0 = groups(dark.sum(axis=0) > 0.5 * img.shape[0])[0]
    xt, yt = TICKS[panel]
    if panel == "d" and copy == "working paper":
        xt = range(-2, 13, 2)      # this copy also draws the smallest market size, so its axis starts at -2
    yp = [p for p in groups(dark[:, int(x0) - 5:int(x0) - 3].any(axis=1))][:len(yt)][::-1]
    y0 = int(round(yp[0]))
    xp = [p for p in groups(dark[y0 + 4:y0 + 6].any(axis=0)) if p > x0 - 3]
    fx, fy = np.polyfit(list(xt)[:len(xp)], xp, 1), np.polyfit(yp, list(yt), 1)
    err = max(np.abs(np.polyval(fx, list(xt)) - xp).max(), np.abs((np.polyval(fy, yp) - yt) / fy[0]).max()) \
        if len(xp) == len(xt) else 99
    if err > 1:
        raise SystemExit(f"panel {panel}: ticks not found where the printed values put them (residual {err:.1f} pixels)")
    return fx, fy, err


def line_at(img, col, top_free):
    """Row of the centre of the blue line in an image column (interpolated between the two nearest columns)."""
    def centre(c):
        r, b = img[:, c, 0].astype(float), img[:, c, 2].astype(float)
        w = np.clip(b - r, 0, None)
        w[w < 40] = 0
        w[:top_free] = 0
        return np.nan if w.sum() == 0 else (w * np.arange(len(w))).sum() / w.sum()
    lo = int(np.floor(col))
    a, b = centre(lo), centre(min(lo + 1, img.shape[1] - 1))
    if np.isnan(a) or np.isnan(b):
        return a if np.isnan(b) else b
    return a + (b - a) * (col - lo)


def covered(img, col):
    """True where the dashed (orange) data line touches or hides the solid line, so the centre cannot be trusted.
    An image column with neither colour lies past the end of both lines: it says nothing about the point."""
    seen = False
    for c in range(int(np.floor(col)) - 1, int(np.floor(col)) + 3):
        if not 0 <= c < img.shape[1]:
            continue
        r, b = img[:, c, 0].astype(int), img[:, c, 2].astype(int)
        blue, orange = np.flatnonzero(b - r > 60), np.flatnonzero(r - b > 60)
        if len(blue) == 0 and len(orange) == 0:
            continue
        seen = True
        if len(blue) == 0 or (len(orange) and np.abs(blue[:, None] - orange[None, :]).min() <= 3):
            return True
    return not seen


def images(pdf, page):
    doc = fitz.open(pdf)
    out = []
    for x in doc[page - 1].get_images(full=True):
        r = doc[page - 1].get_image_rects(x[0])[0]
        out.append((round(r.y0 / 100), r.x0, np.asarray(Image.open(io.BytesIO(doc.extract_image(x[0])["image"])).convert("RGB"))))
    out.sort(key=lambda t: (t[0], t[1]))
    return dict(zip("abcd", (t[2] for t in out)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wp", required=True)
    ap.add_argument("--jme", required=True)
    a = ap.parse_args()
    for pdf in (a.wp, a.jme):
        if not pathlib.Path(pdf).exists():
            raise SystemExit(f"{pdf} not found: the paper's PDF is not in this repository. Working paper: "
                             "https://doi.org/10.24148/wp2024-33. Article: https://doi.org/10.1016/j.jmoneco.2025.103875")
    # the 15 plotted market sizes of panel (d) sit at the model's own log sales: only the heights are read there
    cross = pd.read_csv(ROOT / "out" / "fig5_cross_authors.csv").log_sales_2023[1:]
    rows = []
    for copy, pdf, page in (("working paper", a.wp, 44), ("journal", a.jme, 22)):
        for panel, img in images(pdf, page).items():
            fx, fy, err = calibrate(img, panel, copy)
            print(f"{copy}, panel {panel}: image {img.shape[1]} x {img.shape[0]}, largest tick residual {err:.2f} pixel")
            # the legend sits at the top centre; a line column that crosses it is read below the legend box
            for x in (cross if panel == "d" else YEARS):
                col = np.polyval(fx, x)
                near_legend = 0.36 * img.shape[1] < col < 0.68 * img.shape[1]
                row = line_at(img, col, int(0.24 * img.shape[0]) if near_legend else 0)
                rows.append((copy, panel, round(float(x), 6), np.polyval(fy, row), abs(fy[0]), covered(img, col)))
    pd.DataFrame(rows, columns=["copy", "panel", "x", "read_off", "one_pixel", "covered"]).to_csv(
        ROOT / "out" / "fig5_read_off.csv", index=False, float_format="%.7g")


if __name__ == "__main__":
    main()
