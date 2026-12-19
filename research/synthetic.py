"""Synthetic markets with known expected growth, used to test the harness and interval calibration."""
import numpy as np

from validation import H, MAIN, Users

TAILS = {"finite": (2.5, 0.65), "heavy": (1.3, 0.65), "heavy_gains": (1.3, 0.95)}  # tail index, share of gains
CAP, XM = 30_000.0, 5.0


def mean_size(alpha):
    """Mean of a Pareto(alpha, XM) value clipped at CAP."""
    return XM * alpha / (alpha - 1) - XM ** alpha * CAP ** (1 - alpha) / (alpha - 1)


def generate(u: Users, rng, beta: float, tail: str, zero_growth=False, density=0.013):
    """Same users, segments and ages as Market C; simulated value paths. Returns Users and true growth into each horizon."""
    alpha, up = TAILS[tail]
    keep = np.isin(u.segment, MAIN)
    seg, obs = u.segment[keep], u.observed[keep]
    n = len(seg)
    up = 0.5 if zero_growth else up
    frail = rng.gamma(0.5, 2.0, n)  # persistent differences between users, mean 1
    v = np.zeros((n, len(H)))
    v[:, 0] = rng.lognormal(1.2, 0.8, n)
    true = []
    for j in range(len(H) - 1):
        t = np.linspace(H[j], H[j + 1], 60)
        rate = density * np.trapezoid((t / 30) ** -beta, t)
        k = rng.poisson(rate * frail)
        ev = np.repeat(np.arange(n), k)
        size = np.minimum(XM * rng.random(len(ev)) ** (-1 / alpha), CAP) * np.where(rng.random(len(ev)) < up, 1, -1)
        v[:, j + 1] = v[:, j] + np.bincount(ev, size, n)
        true.append(rate * (2 * up - 1) * mean_size(alpha))
    return Users(seg, obs, v), np.array(true)
