"""Checks of the translation and of two helper steps. Run after code/run_model.py --cost authors. Writes test/RESULT.txt.

1. Every series of the Python model against the authors' own script run in GNU Octave (test/make_octave_copy.py first,
   then `octave-cli authors_octave.m` in test/work).
2. The closed forms against a numerical maximization of the firm's problem (section 6.2 of the paper, functional forms
   of 6.3), on a grid of market sizes and computing prices.
3. The flag for a hidden point of Figure 5, on drawn test images, and the years of the cards used.
"""
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.optimize import brentq, minimize

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
import model as m  # noqa: E402
import read_figure5  # noqa: E402
from computing_cost import cost_series  # noqa: E402

lines = []


def say(name, ok, extra=""):
    lines.append(f"{name}: {'passed' if ok else 'failed'}{extra}")


for part in ("time", "cross"):
    for f in (ROOT / "out" / f"fig5_{part}_authors.csv", ROOT / "test" / "work" / f"octave_{part}.csv"):
        if not f.exists():
            raise SystemExit(f"{f.relative_to(ROOT)} is missing: made by code/run_model.py --cost authors, and by "
                             "make_octave_copy.py followed by authors_octave.m run in GNU Octave (see README.md)")
    a = pd.read_csv(ROOT / "out" / f"fig5_{part}_authors.csv")
    b = pd.read_csv(ROOT / "test" / "work" / f"octave_{part}.csv")
    cols = [c for c in b.columns if c != "year"]
    gap = max(np.max(np.abs(a[c] - b[c]) / np.where(b[c] == 0, 1, np.abs(b[c]))) for c in cols)
    say(f"Python against the authors' script in Octave, {part} series ({len(cols)} columns, {len(b)} rows)",
        gap < 1e-9, f" (largest relative gap {gap:.1e})")


def ai_profit(mu, q, log_inputs):
    la, c = np.exp(log_inputs)
    return mu * m.Phi * m.rho * (m.A * la) ** m.alpha * c ** m.gamma - la - q * c


def best(mu, q):
    start = np.log([m.ai_labor(mu, q), m.computing(mu, q)]) + [0.4, -0.3]
    scale = ai_profit(mu, q, start) or 1
    r = minimize(lambda z: -ai_profit(mu, q, z) / abs(scale), start, method="Nelder-Mead",
                 options=dict(xatol=1e-10, fatol=1e-15, maxiter=20000))
    return np.exp(r.x), ai_profit(mu, q, r.x)


gaps = []
for q in (0.49, 0.1, 0.022):
    for mu in (0.5, 1.0, 1.6):
        (la, c), _ = best(mu, q)
        gaps += [la / m.ai_labor(mu, q) - 1, c / m.computing(mu, q) - 1]
say("AI labor and computing (lines 23 and 25) against numerical maximization, 9 cases", np.max(np.abs(gaps)) < 1e-5)

exact, script = [], []
for q in (0.49, 0.1, 0.022):
    root = brentq(lambda mu: best(mu, q)[1] - m.chi, 0.05, 50)
    exact.append(root / m.threshold(q, form="exact") - 1)
    script.append(m.threshold(q) / root)
say("Threshold solved exactly from condition 17 against numerical maximization, 3 cases", np.max(np.abs(exact)) < 1e-5)
same = np.allclose(script, 1, atol=1e-3)
lines.append("Threshold as written in the authors' script (line 37) against numerical maximization, 3 cases: "
             + ("equal" if same else "smaller, by the same factor in each case: " + ", ".join(f"{s:.4f}" for s in script)))
alt = m.chi ** (1 / (1 - m.rts))
say(f"The script's threshold equals the exact one at a fixed cost of chi^(1/(1-alpha-gamma)) = {alt:.3g}",
    np.isclose(m.threshold(0.1), m.threshold(0.1, form="exact", fixed_cost=alt)))
a, g = m.alpha, m.gamma
printed = [q ** g / (m.A ** a * (a ** (1 - g) * g ** g) ** (a + g)) * (m.chi / (1 - (a + g) * a ** -g * g ** g)) ** (1 - a - g)
           / m.threshold(q) for q in (0.49, 0.1, 0.022)]
lines.append("Closed form printed in the working paper, Online Appendix E.1.3 (PDF page 98), over the script's threshold, 3 cases: "
             + ", ".join(f"{s:.4f}" for s in printed) + ". The exact solution over the script's: "
             + ", ".join(f"{1 / s:.4f}" for s in script))


def drawn(blue_to, orange_row):
    """A white image with a blue line at rows 40 to 43 up to a column and, if asked, an orange line across it."""
    img = np.full((100, 100, 3), 255, np.uint8)
    img[40:44, 10:blue_to] = (0, 114, 189)
    if orange_row is not None:
        img[orange_row:orange_row + 4, 10:90] = (217, 83, 25)
    return img


say("Hidden-point flag: not set at the free end of a line, set where the data line touches it or lies over it",
    not read_figure5.covered(drawn(51, None), 50) and read_figure5.covered(drawn(90, 45), 50)
    and read_figure5.covered(drawn(90, 40), 50) and read_figure5.covered(drawn(20, None), 50))
say("Cards used are all released in 2010 to 2023", cost_series()[1].year.between(2010, 2023).all())
(ROOT / "test" / "RESULT.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
