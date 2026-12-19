"""Run every planned experiment and write results/*.csv. Usage: python research/backtest.py"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl

import validation as va
from common import HORIZONS, ROOT, SEED, load_ref
from models import MODELS, activity_beta, integral, production_curve

H, MAIN, RULES = va.H, va.MAIN, va.RULES
IDX = {h: i for i, h in enumerate(HORIZONS)}


def q(x, level=.95):
    return tuple(map(float, np.quantile(x, [(1 - level) / 2, (1 + level) / 2])))


def current(u, reps=1000, lag=RULES["lag_days"], seed=SEED):
    """Statistics and base horizon per main segment today."""
    rng, x = np.random.default_rng(seed), va.snapshot(u, 0, lag)
    st = {s: va.make_stats(x[u.segment == s], va.weights((u.segment == s).sum(), reps, rng)) for s in MAIN}
    return st, {s: va.base_index(st[s].n[0]) for s in MAIN}


# E1 ------------------------------------------------------------------------------------------
def e1_cells(res):
    rows = []
    for (s, back, b, h), r in res.items():
        for m in MODELS:
            e = r[m] - r["truth"]
            rows.append((s, back, b, h, h - b, m, float(r["truth"][0]), float(r["truth"][1:].std()), float(r[m][0]), float(e[0]), *q(e[1:], .9)))
    return pl.DataFrame(rows, orient="row", schema=["segment", "days_back", "base", "horizon", "lead", "model", "true_growth", "true_se", "predicted", "error", "err_lo90", "err_hi90"])


def e1_summary(res):
    rows = []
    for m in MODELS:
        l = {s: float(v[0]) for s, v in va.losses(res, m).items()}
        cmp = {b: va.compare(res, m, b) for b in RULES["baselines"]}
        e = np.concatenate([[r[m][0] - r["truth"][0]] for r in res.values()])
        rows.append((m, float(np.mean(list(l.values()))), *[l.get(s) for s in MAIN], float(np.sqrt(np.mean(e ** 2))), float(e.mean()),
                     cmp["flat"]["diff"], cmp["flat"]["lo"], cmp["flat"]["hi"], cmp["production"]["diff"], cmp["production"]["lo"], cmp["production"]["hi"]))
    return pl.DataFrame(rows, orient="row", schema=["model", "loss", *[f"loss_{s}" for s in MAIN], "rmse_vtd", "mean_error_vtd", "vs_flat", "vs_flat_lo", "vs_flat_hi", "vs_prod", "vs_prod_lo", "vs_prod_hi"])


def e1_bias(res):
    return pl.DataFrame([(m, s, *v) for m in MODELS for s, v in va.signed_error(res, m).items()], orient="row", schema=["model", "segment", "mean_error", "lo", "hi"])


# E2 ------------------------------------------------------------------------------------------
def e2_ab():
    rows = []
    for (mk, s), g in load_ref().filter(pl.col("supported")).sort("horizon_days").group_by(["market", "segment"], maintain_order=True):
        d, v = g["horizon_days"].to_numpy().astype(float), g["vtd"].to_numpy()
        for b in (90, 120, 150):
            fit, out = d <= b, d > b
            if d[fit][-1:] != b or not out.any() or fit.sum() < 4:
                continue
            base, growth = v[fit][-1], v[fit][-1] - v[0]
            pred = {"flat": np.full(out.sum(), base), "production": production_curve(d[fit], v[fit][None], d[out])[0],
                    **{n: base + growth * integral(x, b, d[out]) / integral(x, 7, b) for n, x in (("linear", 0.), ("sqrt", .5), ("log", 1.))}}
            for n, p in pred.items():
                rows += [(mk, s, b, int(h), n, float(t), float(z), float(np.log(z / t))) for h, t, z in zip(d[out], v[out], p)]
    return pl.DataFrame(rows, orient="row", schema=["market", "segment", "base", "horizon", "model", "actual", "predicted", "log_error"])


# E3 ------------------------------------------------------------------------------------------
def e3_size(u, reps=2000):
    rng, rows = np.random.default_rng(SEED), []
    for s in MAIN:
        m = (u.segment == s) & (u.observed >= 163)
        v = u.value[m]
        d1, d2 = v[:, IDX[90]] - v[:, IDX[30]], v[:, IDX[150]] - v[:, IDX[90]]
        w = va.weights(m.sum(), reps, rng)
        size = lambda d: (w @ d) / (w @ (d != 0).astype(float))
        diff = size(d2) - size(d1)
        pa = [(w @ (d != 0).astype(float)) / w.sum(1) for d in (d1, d2)]
        rows.append((s, int(m.sum()), float(pa[0][0]), float(pa[1][0]), float(size(d1)[0]), float(size(d2)[0]), float(diff[0]), *q(diff[1:])))
    return pl.DataFrame(rows, orient="row", schema=["segment", "n", "active_30_90", "active_90_150", "size_30_90", "size_90_150", "difference", "lo95", "hi95"])


def e3_groups(u, reps=2000):
    rng, rows = np.random.default_rng(SEED), []
    for s in MAIN:
        m = (u.segment == s) & (u.observed >= 133)
        v = u.value[m]
        early = (np.diff(v[:, :IDX[30] + 1], axis=1) != 0).any(1)
        g = v[:, IDX[120]] - v[:, IDX[30]]
        for name, a in (("changed D7-30", early), ("unchanged D7-30", ~early)):
            b = va.weights(a.sum(), reps, rng) @ g[a] / a.sum()
            rows.append((s, name, int(a.sum()), float(a.mean()), float(b[0]), *q(b[1:])))
    return pl.DataFrame(rows, orient="row", schema=["segment", "group", "n", "share", "growth_30_120", "lo95", "hi95"])


# E4 ------------------------------------------------------------------------------------------
def e4_cohort(u, reps=1000):
    """Predict V(h) for users who settled at h after the cutoff, from users settled at h before it."""
    rng, now, rows, boot = np.random.default_rng(SEED), va.snapshot(u, 0), [], {}
    for back in (30, 60):
        past = va.snapshot(u, back)
        for s in MAIN:
            x, y = past[u.segment == s], now[u.segment == s]
            early = (np.diff(np.nan_to_num(x[:, :IDX[30] + 1]), axis=1) != 0).any(1)
            w = va.weights(len(x), reps, rng)
            for h in (60, 90, 120, 150):
                j, i30 = IDX[h], IDX[30]
                old, new = ~np.isnan(x[:, j]), np.isnan(x[:, j]) & ~np.isnan(y[:, j])
                at30 = ~np.isnan(x[:, i30])
                if min(old.sum(), (new & at30).sum()) < 200:
                    continue
                new &= at30
                avg = lambda a, z: (w @ np.where(a, np.nan_to_num(z), 0)) / (w @ a.astype(float))
                inc = np.nan_to_num(x[:, j]) - np.nan_to_num(x[:, i30])
                lvl = avg(new, x[:, i30])  # newcomers' own D30 value, known at the cutoff
                share = avg(new, early.astype(float))
                p = {"mature mean": avg(old, x[:, j]), "paired increments": lvl + avg(old, inc),
                     "reweighted by early activity": lvl + share * avg(old & early, inc) + (1 - share) * avg(old & ~early, inc)}
                t = avg(new, y[:, j])
                se = t[1:].std()
                for n, z in p.items():
                    e = z - t
                    rows.append((s, back, h, int(old.sum()), int(new.sum()), n, float(t[0]), float(z[0]), float(e[0]), *q(e[1:], .9)))
                    boot.setdefault(n, {}).setdefault(s, []).append((e / se) ** 2)
    loss = {n: np.mean([np.mean(v, 0) for v in d.values()], 0) for n, d in boot.items()}
    out = []
    for n, l in loss.items():
        d = l - loss["mature mean"]
        lo, hi = q(d[1:]) if n != "mature mean" else (0., 0.)
        out.append((n, float(l[0]), float(d[0]), 2 * float(d[0]) - hi, 2 * float(d[0]) - lo))
    return (pl.DataFrame(rows, orient="row", schema=["segment", "days_back", "horizon", "n_old", "n_new", "estimator", "actual_new_users", "predicted", "error", "lo90", "hi90"]),
            pl.DataFrame(out, orient="row", schema=["estimator", "loss", "vs_mature_mean", "lo95", "hi95"]))


# E5 ------------------------------------------------------------------------------------------
def e5_tails(u):
    """Growth to base + 60 days under user removal and one added extreme user, for every growth model."""
    rows, big = [], (19_500., -29_000.)
    def grow(v):
        st, base = current(v, reps=0)
        return {(s, m): float(f(st, base, s, np.array([base0[s] + 2]))[0, 0]) if base[s] == base0[s] else np.nan for s in MAIN for m, f in MODELS.items()}
    _, base0 = current(u, reps=0)
    ref, infl = grow(u), va.influential(u)
    loo = {}
    for i in infl:
        g = grow(u.take(np.arange(len(u.observed)) != i))
        for m in MODELS:
            loo.setdefault((u.segment[i], m), []).append(g[(u.segment[i], m)])
    for s in MAIN:
        n = int((~np.isnan(va.snapshot(u, 0)[u.segment == s][:, base0[s]])).sum())
        for m in MODELS:
            a = np.array(loo[(s, m)])
            rows.append((s, m, int(H[base0[s]]), int(H[base0[s] + 2]), ref[(s, m)], float(np.nanmin(a)), float(np.nanmax(a)), big[1] / n, big[0] / n))
    return pl.DataFrame(rows, orient="row", schema=["segment", "model", "base", "horizon", "growth", "min_without_1_user", "max_without_1_user", "level_shift_if_one_loss", "level_shift_if_one_gain"])


# E6 ------------------------------------------------------------------------------------------
def e6_transfer():
    ref = load_ref().filter(pl.col("supported"))
    g = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in ref.to_dicts()}
    segs, rows = ["aurora", "dune", "ember", "iris"], []
    for h in (90, 120, 150, 180, 210):
        lg = {(m, s): np.log(g[(m, s, h)] / g[(m, s, 30)]) for m in "AB" for s in segs}
        for a, b in (("A", "B"), ("B", "A")):
            for s in segs:
                rest = [t for t in segs if t != s]
                steep = np.mean([lg[(b, t)] - lg[(a, t)] for t in rest])
                for n, p in (("direct", lg[(a, s)]), ("steepness from other segments", lg[(a, s)] + steep), ("target-market average, no segment", np.mean([lg[(b, t)] for t in rest]))):
                    rows.append((h, a, b, s, n, float(np.exp(lg[(b, s)])), float(np.exp(p)), float(np.exp(abs(p - lg[(b, s)])))))
    return pl.DataFrame(rows, orient="row", schema=["horizon", "from", "to", "segment", "method", "actual_growth", "predicted_growth", "error_factor"])


# E7 ------------------------------------------------------------------------------------------
def _e7(lag):
    u = va.load_users()
    res = va.run(u, MODELS, reps=400, lag=lag)
    d = va.decide(u, MODELS, res, check_users=False)
    s = e1_summary(res).select("model", "loss", "rmse_vtd", "mean_error_vtd", "vs_flat", "vs_flat_hi", "vs_prod")
    return s.join(d.select("model", "beats_flat_interval", "no_signed_bias", "adopted"), on="model", how="left", maintain_order="left").with_columns(lag=pl.lit(lag), cells=pl.lit(len(res)))


def e7_lag():
    with ProcessPoolExecutor(4) as ex:
        return pl.concat(list(ex.map(_e7, [0, 10, 13, 16, 20])))


# E8 ------------------------------------------------------------------------------------------
def e8_empirical(res):
    """Do 80% forecast intervals, widened for noise in the truth, contain the later observed growth?"""
    rows = []
    for (s, back, b, h), r in res.items():
        for m in MODELS:
            e = r[m] - r["truth"]
            lo, hi = q(e[1:], .8)
            rows.append((s, back, b, h, m, 2 * e[0] - hi <= 0 <= 2 * e[0] - lo))
    return pl.DataFrame(rows, orient="row", schema=["segment", "days_back", "base", "horizon", "model", "covered"])


def main():
    out = ROOT / "results"
    u = va.load_users()
    t = time.time()
    res = va.run(u, MODELS)
    tables = {"e1_cells": e1_cells(res), "e1_summary": e1_summary(res), "e1_bias": e1_bias(res), "e1_decision": va.decide(u, MODELS, res),
              "e2_ab": e2_ab(), "e3_size": e3_size(u), "e3_groups": e3_groups(u), "e5_tails": e5_tails(u), "e6_transfer": e6_transfer(),
              "e7_lag": e7_lag(), "e8_empirical": e8_empirical(res)}
    tables["e4_cohort"], tables["e4_summary"] = e4_cohort(u)
    st, base = current(u)
    b = activity_beta(st, base)
    tables["activity_beta"] = pl.DataFrame({"beta": [float(b[0])], "lo95": [q(b[1:])[0]], "hi95": [q(b[1:])[1]]})
    for n, d in tables.items():
        d.write_csv(out / f"{n}.csv", float_precision=6)
    print(f"rules {va.rules_hash()}; {len(res)} backtest cells; {len(tables)} tables in {time.time() - t:.0f}s")
    return tables


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
