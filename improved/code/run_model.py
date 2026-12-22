"""Run the model on a computing cost series and draw Figure 5.

  python3 code/run_model.py --cost ours      the series built by computing_cost.py from public data (default)
  python3 code/run_model.py --cost authors   the series in the authors' workbook
Writes out/fig5_time_<cost>.csv, out/fig5_cross_<cost>.csv and out/fig5_<cost>.png.
"""
import argparse
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import model
from computing_cost import cost_series

ROOT = pathlib.Path(__file__).resolve().parents[1]


def authors_data():
    book = ROOT / "inputs" / "Moments_for_Model.xlsx"
    if not book.exists():
        raise SystemExit("inputs/Moments_for_Model.xlsx is missing: the authors' workbook, from their GitHub repository "
                         "jonathanjadams/rise-of-ai-pricing-theory. Run python3 code/fetch_inputs.py")
    t = pd.read_excel(book, sheet_name="Time-Series", usecols="A:E", nrows=14)
    t.columns = ["year", "ai_share", "pricing_share", "adoption", "cost"]
    c = pd.read_excel(book, sheet_name="Cross-Section-2023", usecols="A:H", nrows=20)
    c.columns = ["group", "logsales", "ai_share", "adoption", "firms", "adopters", "pricing_jobs", "ai_pricing_jobs"]
    return t, c


def run(which):
    t, c = authors_data()
    year = t.year.to_numpy(float)
    cost = t.cost.to_numpy() if which == "authors" else cost_series()[0].cost.to_numpy()
    r = model.solve(year, cost)
    time = pd.DataFrame({"year": t.year, "cost": cost, "trend": r["trend"], "model_adoption": r["adoption"],
                         "model_share": r["share"]})
    cross = pd.DataFrame({k: r[k] for k in ("mu", "share_2010", "revenue_2010", "markup_2010", "share_2023",
                                            "revenue_2023", "markup_2023")})
    cross["log_sales_2023"] = np.log(cross.revenue_2023)
    return time, cross, t, c


def draw(time, cross, t, c, path):
    fig, ax = plt.subplots(2, 2, figsize=(10, 7.4))
    kw = dict(lw=2, color="#0072BD"), dict(lw=2, ls="--", color="#D95319")
    for a, x, y, dx, dy, lab, title in (
            (ax[0, 0], time.year, time.trend, time.year, time.cost, "Trend", "(a) AI computing cost, 2023 dollars per GFLOPS"),
            (ax[0, 1], time.year, time.model_adoption, t.year, t.adoption, "Model", "(b) Share of firms using AI pricing"),
            (ax[1, 0], time.year, time.model_share, t.year, t.ai_share, "Model", "(c) AI share of pricing labor"),
            (ax[1, 1], cross.log_sales_2023[1:], cross.share_2023[1:], c.logsales, c.ai_share, "Model",
             "(d) AI share by log sales, 2023")):            # line 203 leaves out the first market size
        a.plot(x, y, label=lab, **kw[0])
        a.plot(dx, dy, label="Data", **kw[1])
        a.set_title(title, fontsize=10)
        a.set_ylim(bottom=0)
        a.spines[["top", "right"]].set_visible(False)
        a.legend(loc="upper center", frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cost", default="ours", choices=["ours", "authors"])
    which = ap.parse_args().cost
    time, cross, t, c = run(which)
    time.to_csv(ROOT / "out" / f"fig5_time_{which}.csv", index=False)
    cross.to_csv(ROOT / "out" / f"fig5_cross_{which}.csv", index=False)
    draw(time, cross, t, c, ROOT / "out" / f"fig5_{which}.png")
    print(time.to_string(index=False))
    print(cross[["mu", "share_2023", "log_sales_2023"]].to_string(index=False))
