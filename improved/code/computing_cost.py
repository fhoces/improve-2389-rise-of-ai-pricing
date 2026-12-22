"""Build the yearly cost of AI computing, 2010 to 2023, from public data (our code, from the paper's Online Appendix E.2).

The appendix says: take the GeForce series of Epoch AI's hardware table, deflate release prices by the consumer price
index with 2023 = 1, divide by single precision GFLOPS, average within the release year, and interpolate linearly the
years with no release. Every choice it leaves open is in out/choices.tsv.
Run: python3 code/computing_cost.py [--table present] [--titan paper|name|all]
"""
import argparse
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
YEARS = np.arange(2010, 2024)
PRINTED_2023 = 0.017  # Table F1, last row: the only GeForce card of 2023 has no price in the public table


def need(path, what):
    """Stop with one line when an input is missing."""
    if not path.exists():
        raise SystemExit(f"{path.relative_to(ROOT)} is missing: {what}. Run python3 code/fetch_inputs.py")


def cards(table="2024-11-24", titan="paper"):
    path = ROOT / "inputs" / f"epoch_ml_hardware_{table}.csv"
    need(path, "Epoch AI's table of hardware (epoch.ai, Data on machine learning hardware)")
    d = pd.read_csv(path)
    d = d.rename(columns={"Name of the hardware": "name", "Hardware name": "name", "Release date": "date",
                          "Release price (USD)": "price",
                          "FP32 (single precision) performance (FLOP/s)": "fp32"})
    d = d[d.Manufacturer.eq("NVIDIA")]
    n = d.name.str
    keep = n.contains("GeForce") | n.contains("GTX")           # GTX: one table writes "NVIDIA GTX Titan Black"
    if titan == "paper":
        keep |= n.contains("TITAN Xp")                         # a GeForce 10 card; Titan V is left out
    elif titan == "all":
        keep |= n.contains("titan", case=False)
    d = d[keep].copy()
    d["year"] = d.date.str[:4].astype(int)
    return d[["name", "date", "year", "price", "fp32"]].sort_values("date")


def cost_series(table="2024-11-24", titan="paper", fill_2023=PRINTED_2023):
    need(ROOT / "inputs" / "cpi_u_monthly.csv", "the consumer price index of the Bureau of Labor Statistics, series CUUR0000SA0")
    cpi = pd.read_csv(ROOT / "inputs" / "cpi_u_monthly.csv").groupby("year").cpi_u.mean().round(3)
    d = cards(table, titan).dropna(subset=["price", "fp32"])
    d = d[d.year.isin(YEARS)].copy()                           # leaves out one card of 2008: the series starts in 2010
    d["cost"] = d.price * cpi[2023] / d.year.map(cpi) / (d.fp32 / 1e9)
    by_year = d.groupby("year").cost.mean().reindex(YEARS)
    source = pd.Series(np.where(by_year.notna(), "cards", "interpolated"), YEARS)
    if np.isnan(by_year[2023]):
        by_year[2023] = fill_2023 if fill_2023 is not None else np.nan
        source[2023] = "printed" if fill_2023 is not None else "missing"
    last = by_year.last_valid_index()
    s = by_year.interpolate(method="index", limit_area="inside")
    s[s.index > last] = np.nan
    return pd.DataFrame({"year": YEARS, "cost": s.values, "source": source.values}), d


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", default="2024-11-24", choices=["2024-11-24", "present"])
    ap.add_argument("--titan", default="paper", choices=["paper", "name", "all"])
    a = ap.parse_args()
    s, d = cost_series(a.table, a.titan)
    tag = "" if (a.table, a.titan) == ("2024-11-24", "paper") else f"_{a.table}_{a.titan}"
    s.to_csv(ROOT / "out" / f"computing_cost{tag}.csv", index=False)
    d.to_csv(ROOT / "out" / f"cards_used{tag}.csv", index=False)
    print(s.to_string(index=False))
