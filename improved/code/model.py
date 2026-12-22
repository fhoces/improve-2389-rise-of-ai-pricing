"""The stylized model of section 6: a translation to Python of the authors' MATLAB script ai_pricing_model.m.

Line numbers in the comments are those of the authors' script (repository rise-of-ai-pricing-theory, commit 29f74d1).
"""
import numpy as np

# parameters (lines 8 to 16)
alpha, gamma, beta, A = 0.6, 0.2, 0.75, 0.18
Phi, kappa, eta = 1.0, 1.0, 0.00001
zbar = eta * kappa + np.sqrt(4 * eta * Phi)
rho, chi = 1.0, 0.085
xi, mu_min = 1 / gamma, 0.15
rts = alpha + gamma


def basic_labor(mu, q, w=1.0):                                   # line 21
    return (mu * Phi * beta / w) ** (1 / (1 - beta))


def ai_labor(mu, q, w=1.0):                                      # line 23, equation 23
    return (mu * Phi * (alpha / w) ** (1 - gamma) * A ** alpha * (gamma / q) ** gamma) ** (1 / (1 - alpha - gamma))


def computing(mu, q, w=1.0):                                     # line 25, equation 21
    return (w / q) * (gamma / alpha) * ai_labor(mu, q, w)


def ai_share(mu, q, w=1.0):                                      # line 28
    la, lb = ai_labor(mu, q, w), basic_labor(mu, q, w)
    return la / (la + lb)


def threshold(q, w=1.0, form="script", fixed_cost=chi):          # line 37
    """Smallest market size that adopts. 'script' is the authors' line 37, which made Figure 5: chi enters with power
    one. 'exact' solves condition 17 of the paper, where chi / (1 - alpha - gamma) has power 1 - alpha - gamma."""
    base = (w / alpha) ** alpha * (q / gamma) ** gamma / (Phi * rho * A ** alpha)
    if form == "script":
        return base * fixed_cost / (1 - rts) ** (1 - rts)
    return base * (fixed_cost / (1 - rts)) ** (1 - rts)


def adoption(q, w=1.0, **kw):                                    # line 38, Pareto market sizes
    return np.minimum((mu_min / threshold(q, w, **kw)) ** xi, 1)


def factors(mu, q, w=1.0):                                       # lines 30, 33 and 42
    lb = basic_labor(mu, q, w) ** beta
    ai = A ** alpha * ai_labor(mu, q, w) ** alpha * computing(mu, q, w) ** gamma
    return lb + np.where(mu >= threshold(q, w), ai, 0)


def revenue(mu, q, w=1.0):                                       # line 44
    return mu * (rho * factors(mu, q, w) + zbar ** 2 - eta ** 2 * kappa ** 2) / (4 * eta)


def markup(mu, q, w=1.0):                                        # line 46
    return revenue(mu, q, w) / (kappa * mu * (zbar - eta * kappa) / 2) - 1


def exponential_trend(year, cost):                               # lines 85 to 87
    X = np.column_stack([year, np.ones(len(year))])
    b = np.linalg.solve(X.T @ X, X.T @ np.log(cost))
    return np.exp(b[1] + b[0] * year)


def market_sizes():                                              # line 94
    return np.exp(np.arange(16) * 0.2 - 2.5)


def solve(year, cost):
    """What the script computes for Figure 5 (lines 84 to 87 and 93 to 122), from the years and the computing cost.
    Not translated, because no figure uses them: the elasticity of lines 88 to 91 and the slopes of lines 124 to 134."""
    q = exponential_trend(year, cost)
    mu = market_sizes()
    out = {"trend": q, "share": ai_share(1.0, q), "adoption": adoption(q), "mu": mu}
    for tag, qq in (("2010", q[0]), ("2023", q[-1])):
        out[f"share_{tag}"] = ai_share(mu, qq) * (mu > threshold(qq))
        out[f"revenue_{tag}"] = revenue(mu, qq)
        out[f"markup_{tag}"] = markup(mu, qq)
    return out
