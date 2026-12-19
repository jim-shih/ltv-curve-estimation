"""Feasibility of behavioural features for mean estimation. No candidate is scored on held-out outcomes.

Two-phase view: X (value at cutoff e) is known for N users mature at e; Y (value at h) for n <= N users mature at h.
rule "official": days_observed >= h. rule "settled": days_observed >= h + 13 (same lag on the cutoff).
Usage: uv run python research/behaviour_estimators.py
"""
import time

import numpy as np
import polars as pl

import validation as va
from common import HORIZONS, ROOT, SEED

H, MAIN = va.H, va.MAIN
IDX = {h: i for i, h in enumerate(HORIZONS)}
FRAGILE = [("borealis", h) for h in (60, 90, 120, 150)] + [("cobalt", h) for h in (120, 150)]
LAG = {"official": 0, "settled": 13}
TAIL = 5000     # illustrative boundary; 1000 to 10000 are also reported
REPS = 2000


def q(x, level=.9):
    x = x[np.isfinite(x)]
    return tuple(map(float, np.quantile(x, [(1 - level) / 2, (1 + level) / 2])))


def cells(u, rule):
    for s in MAIN:
        m = u.segment == s
        for h in HORIZONS:
            if h > 30 and (u.observed[m] >= h).sum() >= 500:
                yield s, h, u.observed[m] - LAG[rule], u.value[m]


def changed_by(v, e):
    """Any recorded change between D7 and the cutoff."""
    return (np.diff(v[:, :IDX[e] + 1], axis=1) != 0).any(1)


def drop_top(y, k):
    return np.argsort(-np.abs(y - y.mean()))[k:]


# 1 and 2 --------------------------------------------------------------------------------------
def correlation(u, rng):
    """rho(X, Y), and variance relative to the mature mean: best b gives 1 - (1 - n/N) rho^2; b = 1 is the paired form."""
    rows = []
    for rule in LAG:
        for s, h, age, v in cells(u, rule):
            y_ok = age >= h
            if y_ok.sum() < 100:
                continue
            for e in [x for x in HORIZONS if x < h]:
                n, N = int(y_ok.sum()), int((age >= e).sum())
                x, y = v[y_ok, IDX[e]], v[y_ok, IDX[h]]
                f = 1 - n / N
                def stat(a, b):
                    sx, sy, c = a.var(), b.var(), np.cov(a, b, bias=True)[0, 1]
                    return c / np.sqrt(sx * sy), 1 - f * (2 * c - sx) / sy, c / sx
                r, v1, slope = stat(x, y)
                r1, v1_1, _ = stat(*(z[drop_top(y, 1)] for z in (x, y)))
                r5, _, _ = stat(*(z[drop_top(y, 5)] for z in (x, y)))
                lo = hi = None
                if e == 30:
                    b = []
                    for _ in range(300):
                        i = rng.integers(0, n, n)
                        b.append(np.corrcoef(x[i], y[i])[0, 1])
                    lo, hi = q(np.array(b))
                rows.append((rule, s, h, e, n, N, f, r, lo, hi, r1, r5, slope, 1 - f * r * r, v1, 1 - f * r1 * r1, v1_1))
    return pl.DataFrame(rows, orient="row", schema=["rule", "segment", "horizon", "cutoff", "n", "N", "new_share", "rho", "rho_lo90", "rho_hi90", "rho_without_top1",
        "rho_without_top5", "best_slope", "var_ratio_best_slope", "var_ratio_paired", "var_ratio_best_slope_without_top1", "var_ratio_paired_without_top1"])


def groups(v):
    """Fixed D30 groups: unchanged; changed x sign of D30 value x above/below median |D30| among changed users."""
    c, x = changed_by(v, 30), v[:, IDX[30]]
    big = np.abs(x) > np.median(np.abs(x[c]))
    return c.astype(int), np.where(c, 1 + 2 * (x > 0) + big, 0)


def estimators(v, age, h, w):
    """Every estimator of the all-cohort mean at h, one value per row of w."""
    old, all30 = age >= h, age >= 30
    x, y = v[:, IDX[30]], v[:, IDX[h]]
    S = lambda a, z=1.0: w @ (a * z * np.ones(len(a)))
    n, N = S(old), S(all30)
    ybar, xn, xN = S(old, y) / n, S(old, x) / n, S(all30, x) / N
    b = (S(old, x * y) / n - xn * ybar) / (S(old, x * x) / n - xn ** 2)
    out = {"mature mean": ybar, "paired from D30 (b=1)": ybar + xN - xn, "regression on D30 (fitted b)": ybar + b * (xN - xn)}
    base = v[:, 0]
    chain = S(age >= 7, base) / S(age >= 7)
    for j in range(1, IDX[h] + 1):
        ok = age >= H[j]
        chain = chain + S(ok, v[:, j] - v[:, j - 1]) / S(ok)
    out["paired chain from D7"] = chain
    for name, g in zip(("stratified own shares", "stratified 5 groups own shares"), groups(v)):
        out[name] = sum(S(old & (g == k)) / n * S(old & (g == k), y) / np.maximum(S(old & (g == k)), 1e-9) for k in np.unique(g))
        d = y - x
        lab = "2 groups" if g.max() == 1 else "5 groups"
        out[f"post-stratified {lab}"] = sum(S(all30 & (g == k)) / N * S(old & (g == k), y) / np.maximum(S(old & (g == k)), 1e-9) for k in np.unique(g))
        out[f"paired and post-stratified {lab}"] = xN + sum(S(all30 & (g == k)) / N * S(old & (g == k), d) / np.maximum(S(old & (g == k)), 1e-9) for k in np.unique(g))
    return out


def comparison(u, rng):
    rows = []
    for rule in LAG:
        W = {s: va.weights((u.segment == s).sum(), REPS, rng) for s in MAIN}
        for s, h, age, v in cells(u, rule):
            if (age >= h).sum() < 100:
                continue
            r = estimators(v, age, h, W[s])
            y = np.where(age >= h, v[:, IDX[h]], np.nan)
            top = np.nanargmax(np.abs(y - np.nanmean(y)))
            keep = np.arange(len(v)) != top
            r1 = estimators(v[keep], age[keep], h, W[s][:, keep])
            se0, se1 = r["mature mean"][1:].std(), r1["mature mean"][1:].std()
            for m, z in r.items():
                lo, hi = q(z[1:])
                o = r1[m][0]
                rows.append((rule, s, h, (s, h) in FRAGILE, m, float(z[0]), float(z[1:].std()), lo, hi, float((z[1:].std() / se0) ** 2),
                             float(o), bool(o * z[0] < 0), float((r1[m][1:].std() / se1) ** 2)))
    return pl.DataFrame(rows, orient="row", schema=["rule", "segment", "horizon", "fragile", "estimator", "estimate", "se", "lo90", "hi90", "var_ratio",
                        "without_top_user", "one_user_flips_sign", "var_ratio_without_top_user"])


# 3 and 4 --------------------------------------------------------------------------------------
def decomposition(u):
    """Between-group share (eta^2) bounds post-stratification; size share says how much of Var(change) is amount, not occurrence."""
    rows = []
    for rule in LAG:
        for s, h, age, v in cells(u, rule):
            m = age >= h
            if m.sum() < 100:
                continue
            g2, g5 = (g[m] for g in groups(v))
            y, d = v[m, IDX[h]], v[m, IDX[h]] - v[m, IDX[30]]
            f = 1 - m.sum() / (age >= 30).sum()
            eta = lambda g, z: sum((g == k).mean() * (z[g == k].mean() - z.mean()) ** 2 for k in np.unique(g)) / z.var()
            eps = lambda g, z: 1 - (1 - eta(g, z)) * (len(z) - 1) / (len(z) - len(np.unique(g)))
            G2, G5 = (g[age >= 30] for g in groups(v))
            def exact(g, G):      # shares W from all users, w from mature users; equals 1 - f eta^2 only when W = w
                k_ = np.unique(G)
                W, w_, mk, vk = (np.array(t) for t in zip(*[((G == k).mean(), (g == k).mean(), y[g == k].mean(), y[g == k].var()) for k in k_]))
                return float(((W ** 2 * vk / w_).sum() + (1 - f) * (W * (mk - W @ mk) ** 2).sum()) / y.var())
            a = d != 0
            p, mu, var = a.mean(), d[a].mean(), d[a].var()
            i = drop_top(y, 1)
            rows.append((rule, s, h, int(m.sum()), f, eta(g2, y), eta(g5, y), eps(g5, y), 1 - f * eta(g2, y), 1 - f * eta(g5, y), eta(g5[i], y[i]), exact(g2, G2), exact(g5, G5), float(G2.mean()), float(g2.mean()),
                         float((g2 == 1).mean() * y[g2 == 1].var() / y.var()), p, float(mu), float(p * mu), float(p * var / d.var()), float(p * (1 - p) * mu ** 2 / d.var()),
                         float(a[g2 == 1].mean()), float(a[g2 == 0].mean())))
    return pl.DataFrame(rows, orient="row", schema=["rule", "segment", "horizon", "n", "new_share", "between_2_groups", "between_5_groups", "between_5_groups_adjusted",
        "var_ratio_poststrat_2", "var_ratio_poststrat_5", "between_5_groups_without_top1", "var_ratio_poststrat_2_exact", "var_ratio_poststrat_5_exact", "share_changed_D7_30_all_users", "share_changed_D7_30", "variance_within_changed_group", "p_change_after_D30",
        "mean_size_if_change", "product_equals_mean_change", "variance_from_size", "variance_from_occurrence", "p_change_if_early_change", "p_change_if_no_early_change"])


# 5 --------------------------------------------------------------------------------------------
def poisson_ci(k, level=.95):
    """Exact interval for a Poisson mean, by bisection on the cumulative probability."""
    from math import exp
    def cdf(c, lam):
        t = total = exp(-lam)
        for i in range(1, c + 1):
            t *= lam / i
            total += t
        return total
    def root(c, p):
        lo, hi = 0., 10. * (c + 5)
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if cdf(c, mid) > p else (lo, mid)
        return lo
    a = (1 - level) / 2
    return (0. if k == 0 else root(k - 1, 1 - a)), root(k, a)


def tails(u):
    rows = []
    for s in MAIN:
        for h in (60, 90, 120, 150, 180, 210):
            y = u.value[(u.segment == s) & (u.observed >= h), IDX[h]]
            if len(y) < 500:
                continue
            for T in (1000, 2000, 5000, 10000):
                for side, a in (("gain", y > T), ("loss", y < -T)):
                    k = int(a.sum())
                    lo, hi = poisson_ci(k)
                    body = np.where(np.abs(y) <= T, y, 0)
                    rows.append((s, h, len(y), T, side, k, 1000 * k / len(y), 1000 * lo / len(y), 1000 * hi / len(y), float(y[a].mean()) if k else None,
                                 float(y[a].sum() / len(y)), float(body.mean()), float(body.std() / len(y) ** .5), float(y.std() / len(y) ** .5)))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n", "threshold", "side", "events", "per_1000", "lo95_per_1000", "hi95_per_1000", "mean_size",
                        "contribution", "body_mean", "body_se", "full_se"])


def borrowing(u, rng):
    """Own body plus a tail term pooled over the four segments, against the official mean."""
    W = {s: va.weights((u.segment == s).sum(), REPS, rng) for s in MAIN}
    rows = []
    for h in (60, 90, 120, 150):
        for T in (1000, 2000, 5000, 10000):
            body, tail, n, full = {}, {}, {}, {}
            for s in MAIN:
                m = u.segment == s
                ok, y = (u.observed[m] >= h).astype(float), np.where(u.observed[m] >= h, u.value[m, IDX[h]], 0)
                big = np.abs(y) > T
                n[s] = W[s] @ ok
                body[s], tail[s], full[s] = W[s] @ (y * ~big) / n[s], W[s] @ (y * big), W[s] @ y / n[s]
            pooled = sum(tail.values()) / sum(n.values())
            for s in MAIN:
                z = body[s] + pooled
                others = sum(tail[t][0] for t in MAIN if t != s) / sum(n[t][0] for t in MAIN if t != s)
                rows.append((s, h, (s, h) in FRAGILE, T, float(full[s][0]), float(full[s][1:].std()), float(body[s][0]), float(tail[s][0] / n[s][0]), float(pooled[0]),
                             float(z[0]), float(z[1:].std()), *q(z[1:]), float(body[s][0] + others)))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "fragile", "threshold", "official_mean", "official_se", "own_body", "own_tail", "pooled_tail",
                        "borrowed_mean", "borrowed_se", "lo90", "hi90", "tail_from_other_segments_only"])


# 6 --------------------------------------------------------------------------------------------
def composition(u, rng):
    """Older = settled at h; newer = settled at 60 but not at h. Mix effect = share gap x group gap in later change."""
    rows = []
    for s in MAIN:
        m = u.segment == s
        age, v = u.observed[m] - 13, u.value[m]
        W, c = va.weights(len(v), REPS, rng), changed_by(v, 30)
        for h in (90, 120, 150):
            old, new = age >= h, (age >= 60) & (age < h)
            if min(old.sum(), new.sum()) < 100:
                continue
            avg = lambda a, z: W @ (a * z) / (W @ a.astype(float))
            d60, dh = v[:, IDX[60]] - v[:, IDX[30]], v[:, IDX[h]] - v[:, IDX[30]]
            share_gap = avg(new, c) - avg(old, c)
            mix = share_gap * (avg(old & c, dh) - avg(old & ~c, dh))
            cond = avg(new & c, d60) - avg(old & c, d60)        # testable part of conditional exchangeability
            drift = avg(new, d60) - avg(old, d60)
            late = avg(new & c, (v[:, IDX[60]] != v[:, IDX[30]])) - avg(old & c, (v[:, IDX[60]] != v[:, IDX[30]]))
            x_gap = avg(new, v[:, IDX[30]]) - avg(old, v[:, IDX[30]])
            rows.append((s, h, int(old.sum()), int(new.sum()), *[z for t in (share_gap, mix, x_gap, drift, cond, late) for z in (float(t[0]), *q(t[1:], .95))]))
    names = ["changed_share_gap", "mix_effect_on_growth", "D30_value_gap", "growth_30_60_gap", "growth_30_60_gap_if_changed", "activity_30_60_gap_if_changed"]
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n_old", "n_new"] + [f"{a}{b}" for a in names for b in ("", "_lo95", "_hi95")])


# Information beyond level and the known split --------------------------------------------------
def features(v, e):
    j = IDX[e]
    d = np.diff(v[:, :j + 1], axis=1)
    mag, tot = np.abs(d).max(1), np.abs(d).sum(1)
    sg = np.sign(d)
    rev = np.zeros(len(v))
    last = np.zeros(len(v))
    for k in range(d.shape[1]):
        rev += (sg[:, k] * last < 0)
        last = np.where(sg[:, k] != 0, sg[:, k], last)
    return {"changed intervals": (d != 0).sum(1), "changed in last interval": d[:, -1] != 0, "log largest change": np.log1p(mag),
            "concentration": np.divide(mag, tot, out=np.zeros(len(v)), where=tot > 0), "sign reversals": rev,
            "log sum of losses": np.log1p(np.where(d < 0, -d, 0).sum(1)), "late minus early pace": np.arcsinh(d[:, -1] / (H[j] - H[j - 1])) - np.arcsinh(d[:, 0] / 7)}


def information(u, rng, perms=1000):
    """Extra in-sample R^2 over known terms (value, signed log value, |log value|, any change D7-e), with two p-values.
    Permutation assumes equal spread for all users. Sign flips keep each user's own spread, so they are the fair test for raw VTD changes."""
    rows = []
    for s in MAIN:
        for e, h in ((30, 90), (30, 120), (30, 150), (60, 120), (90, 150)):
            m = (u.segment == s) & (u.observed >= h + 13)
            v = u.value[m]
            if len(v) < 400:
                continue
            x, delta = v[:, IDX[e]], v[:, IDX[h]] - v[:, IDX[e]]
            c = changed_by(v, e)
            Z = np.column_stack([np.ones(len(v)), x, np.arcsinh(x), np.abs(np.arcsinh(x)), c]).astype(float)
            fs = features(v, e)
            for name, y, keep in (("change itself", delta, np.ones(len(v), bool)), ("change itself, without top user", delta, np.abs(delta) < np.abs(delta).max()),
                                  ("any change", (delta != 0).astype(float), np.ones(len(v), bool)), ("log size of change if any", np.log1p(np.abs(delta)), delta != 0),
                                  ("gain rather than loss if any", (delta > 0).astype(float), delta != 0)):
                std = lambda A: (A - A.mean(0)) / np.where(A.std(0) > 0, A.std(0), 1)
                Qz, Rz = np.linalg.qr(np.column_stack([np.ones(keep.sum()), std(Z[keep, 1:])]))
                Qz = Qz[:, np.abs(np.diag(Rz)) > 1e-8]
                yy = y[keep]
                ry = yy - Qz @ (Qz.T @ yy)
                sst = ((yy - yy.mean()) ** 2).sum()
                P = np.stack([rng.permutation(ry) for _ in range(perms)], 1)
                flip = ry[:, None] * rng.choice([-1., 1.], (len(ry), perms))
                for fname, cols in [("all seven", list(fs.values()))] + [(k, [a]) for k, a in fs.items()]:
                    F = std(np.column_stack(cols).astype(float)[keep])
                    F = F - Qz @ (Qz.T @ F)
                    U, sv, _ = np.linalg.svd(F, full_matrices=False)
                    U = U[:, sv > 1e-6 * max(1, sv[0])]
                    gain, null = ((U.T @ ry) ** 2).sum() / sst, ((U.T @ P) ** 2).sum(0) / sst
                    rows.append((s, e, h, name, fname, int(keep.sum()), float(1 - (ry ** 2).sum() / sst), float(gain), float(gain - null.mean()), float((1 + (null >= gain).sum()) / (perms + 1)),
                                 float((1 + (((U.T @ flip) ** 2).sum(0) / sst >= gain).sum()) / (perms + 1))))
    return pl.DataFrame(rows, orient="row", schema=["segment", "cutoff", "horizon", "outcome", "feature", "n", "r2_known", "extra_r2", "extra_r2_over_chance", "p_permutation", "p_sign_flip"])


def feature_gain(u):
    """Upper limit on the extra variance cut from all seven D30 features: f x extra in-sample R^2 for V(h), official rule."""
    rows = []
    for s, h, age, v in cells(u, "official"):
        m = age >= h
        f, y = 1 - m.sum() / (age >= 30).sum(), v[m, IDX[h]]
        x = v[m, IDX[30]]
        Z = [np.ones(m.sum()), x, np.arcsinh(x), np.abs(np.arcsinh(x)), changed_by(v, 30)[m]]
        F = list(features(v[m], 30).values())
        def r2(cols, keep):
            A = np.column_stack(cols).astype(float)[keep]
            A = A / np.maximum(np.abs(A).max(0), 1e-12)
            e = y[keep] - A @ np.linalg.lstsq(A, y[keep], rcond=None)[0]
            return 1 - e.var() / y[keep].var()
        for k in (0, 1, 5):
            i = drop_top(y, k)
            lvl, known, full = r2(Z[:2], i), r2(Z, i), r2(Z + F, i)
            rows.append((s, h, k, f, lvl, known, full, f * lvl, f * (known - lvl), f * (full - known)))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "top_users_dropped", "new_share", "r2_D30_value", "r2_known", "r2_with_features",
                        "cut_from_D30_value", "further_cut_from_known_terms", "further_cut_from_features"])


def forecast_parts(u, rng):
    """Log growth past support is linear in paired growth, so group forecasts with own shares add up to the pooled one. Where is its variance?"""
    rows = []
    for s, b, h in (("aurora", 180, 210), ("aurora", 180, 240), ("dune", 210, 240), ("dune", 210, 360)):
        m = u.segment == s
        v, age = u.value[m], u.observed[m]
        W, ok = va.weights(len(v), REPS, rng), age >= b
        n, c = W @ ok.astype(float), changed_by(v, 30)
        k = np.log(h / b) / np.log(b / 7)
        level = W @ np.where(ok, v[:, IDX[b]], 0) / n
        d = np.where(ok, v[:, IDX[b]] - v[:, 0], 0)
        g = k * (W @ d) / n
        split = k * ((W @ (d * c)) + (W @ (d * ~c))) / n
        rows.append((s, b, h, float(level[0]), float(g[0]), float(split[0]), float(level[1:].std()), float(g[1:].std()), float((level + g)[1:].std())))
    return pl.DataFrame(rows, orient="row", schema=["segment", "base", "horizon", "level", "log_growth", "log_growth_from_two_groups", "se_level", "se_growth", "se_forecast"])


def homogeneity(u, rng, reps=20000):
    """Could the data tell tail rates apart? Likelihood-ratio test of one common rate, simulated, and its power if one segment's rate is r times the others'."""
    rows = []
    def lr(k, n):
        p = k.sum(-1, keepdims=True) / n.sum()
        with np.errstate(divide="ignore", invalid="ignore"):
            return 2 * np.where(k > 0, k * np.log(k / (n * p)), 0).sum(-1)
    for h in (60, 90, 120, 150):
        for T in (1000, 5000):
            for side in ("gain", "loss"):
                y = [u.value[(u.segment == s) & (u.observed >= h), IDX[h]] for s in MAIN]
                n = np.array([len(a) for a in y])
                k = np.array([((a > T) if side == "gain" else (a < -T)).sum() for a in y])
                if k.sum() < 2:
                    continue
                draw = lambda p: rng.multinomial(k.sum(), p / p.sum(), size=reps)
                null = lr(draw(n.astype(float)), n)
                cut = np.quantile(null, .95)
                pw = [float((lr(draw(n * np.where(np.arange(4) == 2, r, 1.)), n) > cut).mean()) for r in (3, 10)]
                rows.append((h, T, side, *map(int, k), float((null >= lr(k, n) - 1e-9).mean()), *pw))
    return pl.DataFrame(rows, orient="row", schema=["horizon", "threshold", "side", *MAIN, "p_common_rate", "power_if_cobalt_3x", "power_if_cobalt_10x"])


# Algebra on made-up data, and power -----------------------------------------------------------
def synthetic(rng, reps=4000, n=600, N=3000):
    """Nested sample: first n of N have Y. delta shifts newcomers' Y given X."""
    rows = []
    for tail in ("normal", "t3"):
        for rho in (.2, .5, .9):
            for delta in (0., .5):
                f, out = 1 - n / N, {k: [] for k in ("mean", "b1", "fit", "post")}
                for _ in range(reps // 4):
                    draw = (lambda k: rng.normal(size=k)) if tail == "normal" else (lambda k: rng.standard_t(3, k) / 3 ** .5)
                    x = draw(N)
                    y = rho * x + (1 - rho ** 2) ** .5 * draw(N)   # both have SD 1, correlation rho
                    xo, yo = x[:n], y[:n]
                    dx = x.mean() - xo.mean()
                    b = np.cov(xo, yo)[0, 1] / xo.var(ddof=1)
                    g, go = x > 0, xo > 0
                    out["mean"].append(yo.mean()); out["b1"].append(yo.mean() + dx); out["fit"].append(yo.mean() + b * dx)
                    out["post"].append(g.mean() * yo[go].mean() + (1 - g.mean()) * yo[~go].mean())
                    eta = go.mean() * (1 - go.mean()) * (yo[go].mean() - yo[~go].mean()) ** 2 / yo.var()
                    out.setdefault("eta", []).append(eta)
                theory = {"mean": 1., "b1": 1 - f * (2 * rho - 1), "fit": 1 - f * rho ** 2, "post": 1 - f * np.mean(out["eta"])}
                for k in theory:
                    z = np.array(out[k])
                    rows.append((tail, rho, delta, k, float(z.var() * n), float(theory[k]), float(z.mean() - f * delta), float(-f * delta)))
    return pl.DataFrame(rows, orient="row", schema=["tail", "rho", "newcomer_shift", "estimator", "var_ratio_simulated", "var_ratio_formula", "bias_simulated", "bias_formula"])


def power():
    """Best case: normal errors, noise-free truth, best estimator (its error is uncorrelated with the gain).
    Loss difference has mean g and variance 4(1-g)g + 2g^2 per independent cell, in units of the mature mean's variance."""
    return pl.DataFrame([{"variance_cut": g, "independent_cells_for_80pct_power": float(np.ceil((1.96 + .8416) ** 2 * (4 * (1 - g) * g + 2 * g * g) / g ** 2))}
                         for g in (.05, .1, .2, .3, .5, .7, .85)])


def needed(cmp):
    """Variance cut needed for a 90% normal interval to exclude zero at the present estimate."""
    a = cmp.filter((pl.col("rule") == "official") & (pl.col("estimator") == "mature mean") & pl.col("fragile"))
    return a.select("segment", "horizon", "estimate", "se", variance_cut_needed=(1 - (pl.col("estimate") / 1.645 / pl.col("se")) ** 2).clip(0, 1))


def main():
    t, u = time.time(), va.load_users()
    rng = lambda k: np.random.default_rng([SEED, k])
    cmp = comparison(u, rng(1))
    out = {"correlation": correlation(u, rng(0)), "comparison": cmp, "decomposition": decomposition(u), "tails": tails(u), "tail_borrowing": borrowing(u, rng(2)),
           "composition": composition(u, rng(3)), "information": information(u, rng(4)), "feature_gain": feature_gain(u),
           "forecast_parts": forecast_parts(u, rng(6)), "tail_homogeneity": homogeneity(u, rng(7)), "synthetic": synthetic(rng(5)), "power": power(), "sign_needed": needed(cmp)}
    for k, d in out.items():
        d.write_csv(ROOT / f"results/estimator_{k}.csv", float_precision=5)
    print(f"{len(out)} tables in {time.time() - t:.0f}s")
    return out


if __name__ == "__main__":
    main()
