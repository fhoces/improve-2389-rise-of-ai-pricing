"""Compare the computed series with the paper. Run last. Writes out/checks.txt and out/checks.tsv."""
import pathlib

import numpy as np
import pandas as pd

import model
from computing_cost import cost_series
from run_model import authors_data

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
lines, cells = [], []


def verdict(ok):
    return "passed" if ok else "failed"


t, c = authors_data()
f1 = pd.read_csv(ROOT / "inputs" / "targets.tsv", sep="\t")
ours = pd.read_csv(OUT / "fig5_time_ours.csv")
cross = pd.read_csv(OUT / "fig5_cross_ours.csv")
src = cost_series()[0].source

lines.append("A. Computing cost built from public data (2023 value taken as printed, so 13 of 14 years are checked)")
built = src.ne("printed").to_numpy()
ok = (ours.cost.round(3) - f1.cost_usd).abs() < 1e-9
card, between = src.eq("cards").to_numpy(), src.eq("interpolated").to_numpy()
lines.append(f"  Table F1, printed to three decimals: {int(ok[built].sum())} of {int(built.sum())} equal: {verdict(ok[built].all())}"
             f" ({int(ok[card].sum())} of {int(card.sum())} years with cards, {int(ok[between].sum())} of {int(between.sum())} interpolated years)")
lines.append("  2017 is not an independent check: its printed value decided which TITAN cards count")
gap = (ours.cost / t.cost - 1).abs()
lines.append(f"  Authors' workbook: largest gap {100 * gap[built].max():.4f} percent: {verdict(gap[built].max() < 0.04)}; largest gap "
             f"in the years with cards {100 * gap[card].max():.5f} percent, in 2017 {100 * gap[(ours.year == 2017).to_numpy()].max():.5f}")
for y, s, a, b in zip(ours.year, src, ours.cost, f1.cost_usd):
    cells.append(("computing cost", y, s, a, b))

lines.append("B. The authors' workbook against their Table F1")
for col, tgt in (("ai_share", "ai_share_pct"), ("adoption", "adoption_pct")):
    n = int(((100 * t[col] - f1[tgt]).abs() <= 0.00501).sum())
    lines.append(f"  {col}: {n} of 14 equal at two decimals of a percent")

lines.append("C. Model lines from our computing cost against the lines read off the published Figure 5")
read = pd.read_csv(OUT / "fig5_read_off.csv")
main_ok = True
count = {"within": 0, "outside": 0, "no reading": 0}                # journal, every other point, none set apart
for copy in ("journal", "working paper"):
    for p, y, name in (("a", ours.trend, "trend"), ("b", ours.model_adoption, "adoption"),
                       ("c", ours.model_share, "AI share"), ("d", cross.share_2023[1:], "AI share by size")):
        r = read[(read["copy"] == copy) & (read.panel == p)].reset_index(drop=True)
        y = y.reset_index(drop=True)
        k = 0 if p == "a" else len(r) - 1                       # the point set before the figure was read
        g = y[k] / r.read_off[k] - 1
        rest = [i for i in range(len(r)) if i != k]
        diff = (y - r.read_off).abs()
        tol = np.maximum(0.04 * r.read_off.abs(), r.one_pixel)
        inside = diff <= tol
        cov = r.covered.astype(bool) | r.read_off.isna()
        free = [i for i in rest if not cov[i]]
        miss = [i for i in free if not inside[i]]
        if copy == "journal":
            main_ok &= abs(g) <= 0.04
            for i in rest:
                count["no reading" if np.isnan(r.read_off[i]) else "within" if inside[i] else "outside"] += 1
        lab = (lambda i: str(int(r.x[i]))) if p != "d" else (lambda i: f"log sales {r.x[i]:.2f}")
        lines.append(f"  {copy}, panel ({p}) {name}: at {lab(k)} ours {y[k]:.5f}, published {r.read_off[k]:.5f}, gap "
                     f"{100 * g:+.1f} percent: {verdict(abs(g) <= 0.04)}. Other points: {sum(inside[i] for i in free)} of "
                     f"{len(free)} readable ones within 4 percent or one pixel"
                     + (f" (outside: {', '.join(lab(i) for i in miss)})" if miss else "")
                     + f"; {len(rest) - len(free)} hidden by the data line, {sum(bool(inside[i]) for i in rest if cov[i])} of them still within")
        for i in range(len(r)):
            cells.append((f"Figure 5{p}, {copy}", r.x[i], "covered" if cov[i] else "", y[i], r.read_off[i]))
lines.append(f"  Match rule on the journal's figure, the four main points: {verdict(main_ok)}")

lines.append(f"  The same rule on the journal's other {sum(count.values())} points with none set apart, as it was first written: "
             + ", ".join(f"{v} {k}" for k, v in count.items()))

lines.append("D. How much the open choices move the 2023 model values (adoption rate, AI share)")
yr = ours.year.to_numpy(float)


def show(label, cost, years=yr):
    ok = ~np.isnan(cost)
    X = np.column_stack([years[ok], np.ones(ok.sum())])
    b = np.linalg.lstsq(X, np.log(cost[ok]), rcond=None)[0]
    q = np.exp(b[1] + b[0] * 2023)
    lines.append(f"  {label}: {model.adoption(q):.4f}, {model.ai_share(1.0, q):.4f}")


show("default (archived table, 2023 as printed)", ours.cost.to_numpy())
show("the authors' own cost column", t.cost.to_numpy())
show("Epoch AI's present table", cost_series("present")[0].cost.to_numpy())
show("only cards named GeForce or GTX (no TITAN Xp)", cost_series(titan="name")[0].cost.to_numpy())
show("all TITAN cards (with Titan V)", cost_series(titan="all")[0].cost.to_numpy())
show("no printed input: trend fitted on 2010 to 2022", cost_series(fill_2023=None)[0].cost.to_numpy())

q = ours.trend.iloc[-1]
lines.append(f"  threshold solved exactly from condition 17 at the printed fixed cost of {model.chi}: adoption rate "
             f"{model.adoption(q, form='exact'):.7f}; market sizes of panel (d) that adopt: "
             f"{int((cross.mu > model.threshold(q, form='exact')).sum())}, against {int((cross.mu > model.threshold(q)).sum())} with the script's formula")

lines.append("E. The headline (not improved: a result file, no code or postings behind it)")
s = t.set_index("year").ai_share
lines.append(f"  Workbook: 2010 {100 * s[2010]:.2f} percent, 2021 {100 * s[2021]:.2f} percent; 2023 over 2010 = "
             f"{s[2023] / s[2010]:.1f}. The paper: 0.12 percent, 1.61 percent, more than tenfold")
(OUT / "checks.txt").write_text("\n".join(lines) + "\n")
pd.DataFrame(cells, columns=["item", "x", "note", "ours", "published"]).to_csv(OUT / "checks.tsv", sep="\t", index=False, float_format="%.6g")
print("\n".join(lines))
