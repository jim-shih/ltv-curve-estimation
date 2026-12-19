"""Candidate growth models. Each returns growth beyond the base horizon, shape (replicates, targets).

Daily growth is r(t) = c * t^-beta, with c set so that modelled D7-to-base growth equals the paired growth observed.
beta = 0 is a straight line, 0.5 a square root, 1 a logarithm. `activity` takes beta from the decay of activity.
"""
import numpy as np

from validation import H, Stats

LEN = np.diff(H)
MID = (H[1:] + H[:-1]) / 2


def integral(beta, a, b):
    """Integral of t^-beta from a to b; beta may be an array."""
    q = 1 - np.asarray(beta, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(np.abs(q) < 1e-9, np.log(b / a), (b ** q - a ** q) / q)


def activity_beta(st: dict[str, Stats], base: dict[str, int], min_users: int = 200) -> np.ndarray:
    """Decay exponent of activity, pooled over segments: log p = segment - beta log(age) + gamma log(interval length)."""
    rows, y = [], []
    segs = [s for s in st if base[s] >= 2]
    for i, s in enumerate(segs):
        for j in range(base[s]):
            if st[s].n[0, j + 1] >= min_users and st[s].active[0, j] > 0:
                rows.append([float(k == i) for k in range(len(segs))] + [np.log(MID[j]), np.log(LEN[j])])
                y.append(np.log(np.maximum(st[s].active[:, j], 1e-4)))
    return np.clip(-(np.linalg.pinv(np.array(rows)) @ np.array(y))[-2], 0, 2)


def _power(beta_of, winsor=False):
    def f(st, base, s, targets):
        b = base[s]
        beta = np.broadcast_to(beta_of(st, base), st[s].mean.shape[:1])
        total = (st[s].inc_winsor if winsor else st[s].inc)[:, :b].sum(1)
        c = total / integral(beta, H[0], H[b])
        return np.stack([c * integral(beta, H[b], H[j]) for j in targets], 1)
    return f


def flat(st, base, s, targets):
    return np.zeros((len(st[s].mean), len(targets)))


def production_curve(days, curve, target_days):
    """Running maximum, straight-line fit on days, floor at zero, running maximum. `curve` is (replicates, points)."""
    y = np.maximum.accumulate(curve, 1)
    x = days - days.mean()
    slope = (y * x).sum(1) / (x ** 2).sum()
    p = np.maximum(y.mean(1)[:, None] + slope[:, None] * (np.asarray(target_days) - days.mean()), 0)
    return np.maximum.accumulate(np.hstack([y[:, -1:], p]), 1)[:, 1:]


def production(st, base, s, targets):
    b = base[s]
    m = st[s].mean[:, :b + 1]
    allj = np.arange(b + 1, targets[-1] + 1)
    return production_curve(H[:b + 1].astype(float), m, H[allj])[:, targets - b - 1] - m[:, -1:]


MODELS = {
    "flat": flat,
    "production": production,
    "linear": _power(lambda st, b: 0.0),
    "sqrt": _power(lambda st, b: 0.5),
    "log": _power(lambda st, b: 1.0),
    "activity": _power(activity_beta),
    "activity_winsor": _power(activity_beta, winsor=True),
}
