"""The whole published model line against ours, not only the yearly points. Needs the two PDFs, which are not here.

  python3 test/whole_line.py --wp <working paper PDF> --jme <article PDF>
Every image column where the solid line can be seen is read, and compared with our line drawn straight between points,
as the figure draws it. This covers both sides of each point that the dashed data line hides. Writes test/WHOLE-LINE.txt.
"""
import argparse
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
import read_figure5 as f  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--wp", required=True)
ap.add_argument("--jme", required=True)
a = ap.parse_args()
for pdf in (a.wp, a.jme):
    if not pathlib.Path(pdf).exists():
        raise SystemExit(f"{pdf} not found: the paper's PDF is not in this repository. Working paper: "
                         "https://doi.org/10.24148/wp2024-33. Article: https://doi.org/10.1016/j.jmoneco.2025.103875")
time = pd.read_csv(ROOT / "out" / "fig5_time_ours.csv")
cross = pd.read_csv(ROOT / "out" / "fig5_cross_ours.csv")[1:]
ours = {"a": (time.year, time.trend), "b": (time.year, time.model_adoption), "c": (time.year, time.model_share),
        "d": (cross.log_sales_2023, cross.share_2023)}
lines = []
for copy, pdf, page in (("journal", a.jme, 22), ("working paper", a.wp, 44)):
    for panel, img in f.images(pdf, page).items():
        fx, fy, _ = f.calibrate(img, panel, copy)
        x, y = (np.asarray(v, float) for v in ours[panel])
        rows, hidden = [], 0
        for col in range(int(np.polyval(fx, x[0])) + 3, int(np.polyval(fx, x[-1])) - 2):   # not the line's rounded ends
            near_legend = 0.36 * img.shape[1] < col < 0.68 * img.shape[1]
            row = f.line_at(img, col, int(0.24 * img.shape[0]) if near_legend else 0)
            if f.covered(img, col) or np.isnan(row):
                hidden += 1
                continue
            at = (col - fx[1]) / fx[0]
            rows.append((at, np.polyval(fy, row), np.interp(at, x, y)))
        at, read, model = np.array(rows).T
        gap = np.abs(model - read)
        out = gap > np.maximum(0.04 * np.abs(read), abs(fy[0]))
        lines.append(f"{copy}, panel ({panel}): {len(rows)} columns read, {hidden} hidden, largest gap {gap.max() / abs(fy[0]):.1f} pixels, "
                     f"{int(out.sum())} outside 4 percent or one pixel" + (f" (near x = {at[out].mean():.2f})" if out.any() else ""))
(ROOT / "test" / "WHOLE-LINE.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
