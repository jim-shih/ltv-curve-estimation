"""Red-team tests (all post hoc). Usage: python research/redteam.py {e1,level,plasmode,e2,e3,e4,e6,e8,classes,lag}

Nothing here feeds the adoption decision. Users are removed only in runs labelled as sensitivities.
"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl

import validation as va
from backtest import IDX, e4_cohort, q
from common import SEED, load_ref
from models import MODELS, integral, production_curve

H, MAIN, BL = va.H, va.MAIN, va.RULES["baselines"]
CAND = va.RULES["eligible_candidates"]
BON = 1 - .05 / 4


def show(title, d):
    print(f"\n## {title}")
    with pl.Config(tbl_rows=200, tbl_cols=30, float_precision=3, tbl_formatting="ASCII_MARKDOWN", tbl_hide_column_data_types=True, tbl_hide_dataframe_shape=True, tbl_width_chars=250):
        print(d)


def drop(u, i):
    return u.take(np.arange(len(u.observed)) != i)


def err(res, m, s, keep=lambda k: True):
    v = [r[m] - r["truth"] for k, r in res.items() if k[0] == s and keep(k)]
    return np.mean(v, 0) if v else None


def e1():
    u = va.load_users()
    res = va.run(u, MODELS)
    L = {m: va.losses(res, m) for m in MODELS}
    rows = []
    for out in [None, *MAIN]:
        rows.append({"left_out": out or "none", **{m: float(np.mean([L[m][s][0] for s in MAIN if s != out])) for m in MODELS}})
    show("Loss leaving out one segment", pl.DataFrame(rows))
    rows = []
    for m in CAND + ["activity_winsor"]:
        d = np.mean([L[m][s] - L["flat"][s] for s in MAIN], 0)
        lo, hi = np.quantile(d[1:], [.0125, .9875])
        rows.append((m, d[0], d[1:].mean(), float((d[1:] < 0).mean()), lo, hi, 2 * d[0] - hi, 2 * d[0] - lo))
    d = np.mean([L["flat"][s] - L["production"][s] for s in MAIN], 0)
    lo, hi = np.quantile(d[1:], [.0125, .9875])
    rows.append(("flat minus production", d[0], d[1:].mean(), float((d[1:] < 0).mean()), lo, hi, 2 * d[0] - hi, 2 * d[0] - lo))
    show("Loss difference vs flat: percentile and basic intervals (97.5%)", pl.DataFrame(rows, orient="row", schema=["model", "diff", "boot_mean", "share_below_0", "pct_lo", "pct_hi", "basic_lo", "basic_hi"]))
    sc = {k: r["truth"][1:].std() for k, r in res.items()}
    rows = []
    for i in va.influential(u):
        r = {k: v for k, v in va.run(drop(u, i), MODELS, reps=0).items() if k in res}
        l = {m: float(np.mean([v[0] for v in va.losses(r, m, sc).values()])) for m in MODELS}
        rows.append({"user": i, "seg": str(u.segment[i]), "peak": float(u.value[i][np.abs(u.value[i]).argmax()]), "observed": int(u.observed[i]), "cells": len(r), **l,
                     "best": min(CAND + BL, key=l.get), "prod_mean_err": float(np.mean([v["production"][0] - v["truth"][0] for v in r.values()])), **{f"flat_err_{s[:3]}": float(err(r, "flat", s)[0]) for s in ("aurora", "dune")}})
    t = pl.DataFrame(rows)
    show("Who wins when one influential user is removed (sensitivity)", t["best"].value_counts(sort=True))
    show("Removals where flat does not win", t.filter(pl.col("best") != "flat"))
    show("Range of flat mean error, aurora and dune", t.select(pl.col("^flat_err.*$").min().name.suffix("_min"), pl.col("^flat_err.*$").max().name.suffix("_max")))
    show("Production mean error over cells after one removal", t.sort("prod_mean_err").select("user", "seg", "prod_mean_err").head(4))
    # bias test without the four-segment correction that was added during calibration
    rows = []
    for m in CAND:
        iv = [q(err(res, m, s)[1:], .95) for s in MAIN]
        rows.append((m, ", ".join(s for s, (lo, hi) in zip(MAIN, iv) if not lo <= 0 <= hi)))
    show("Segments failing the bias test at plain 95%", pl.DataFrame(rows, orient="row", schema=["model", "fails_in"]))
    # rerun the whole frozen test, with intervals, after removing the single most influential borealis user
    top = [i for i in va.influential(u) if u.segment[i] == "borealis"][0]
    u2 = drop(u, top)
    r2 = va.run(u2, MODELS)
    l2 = {m: {s: float(v[0]) for s, v in va.losses(r2, m).items()} for m in MODELS}
    show(f"Losses without borealis user {top} (rescaled)", pl.DataFrame([{"model": m, "loss": float(np.mean(list(l2[m].values()))), **l2[m], "hi_vs_flat": va.compare(r2, m, "flat")["hi"]} for m in MODELS]))
    show("Frozen rules on that sensitivity sample", va.decide(u2, MODELS, r2, check_users=False))
    rows = []
    for m in ("flat", "production", "linear", "sqrt", "log", "activity"):
        for s in MAIN:
            e = err(res, m, s)
            a, b = np.quantile(e[1:], [(1 - BON) / 2, (1 + BON) / 2])
            lo3, hi3 = q(e[1:], 1 - .05 / 24)
            rows.append((m, s, e[0], a, b, 2 * e[0] - b, 2 * e[0] - a, not a <= 0 <= b, not 2 * e[0] - b <= 0 <= 2 * e[0] - a, not lo3 <= 0 <= hi3))
    show("Signed error: percentile vs basic, 98.75%; last column corrects for 24 tests", pl.DataFrame(rows, orient="row",
         schema=["model", "segment", "error", "pct_lo", "pct_hi", "bas_lo", "bas_hi", "pct_excl0", "basic_excl0", "pct_excl0_24"]))
    rows = []
    for s in ("aurora", "cobalt"):
        for i in [i for i in va.influential(u) if u.segment[i] == s]:
            keep = (np.arange(len(u.observed)) != i) & (u.segment == s)
            r = va.run(u.take(keep), {k: MODELS[k] for k in ("flat", "production", "linear")}, reps=400)
            for m in ("flat", "production", "linear"):
                e = err(r, m, s)
                a, b = np.quantile(e[1:], [(1 - BON) / 2, (1 + BON) / 2])
                rows.append((s, m, i, float(e[0]), float(a), float(b), bool(not a <= 0 <= b)))
    t = pl.DataFrame(rows, orient="row", schema=["segment", "model", "user", "error", "lo", "hi", "excludes0"])
    show("Signed-error verdict after removing each of 10 users", t.group_by("segment", "model").agg(pl.col("error").min().alias("min"), pl.col("error").max().alias("max"), pl.col("excludes0").sum(), pl.len()).sort("segment", "model"))
    rows = []
    for s in ("aurora", "cobalt"):
        for back in va.RULES["cutoffs_days_back"]:
            for m in ("flat", "production", "linear"):
                e = err(res, m, s, lambda k: k[1] == back)
                if e is None:
                    continue
                rows.append((s, m, back, float(e[0]), *q(e[1:], BON)))
    show("Signed error by cutoff", pl.DataFrame(rows, orient="row", schema=["segment", "model", "days_back", "error", "lo", "hi"]))


def level():
    """Production scored on levels, with official and settled fits. Official = days_observed >= n, as the assignment says."""
    u = va.load_users()
    rng = np.random.default_rng(SEED)
    W = {s: va.weights((u.segment == s).sum(), 1000, rng) for s in MAIN}
    errs = {}
    for fit_lag in (13, 0):
        for true_lag in (13, 0):
            for s in MAIN:
                k = u.segment == s
                now = va.make_stats(va.snapshot(u, 0, true_lag)[k], W[s])
                for back in va.RULES["cutoffs_days_back"]:
                    st = va.make_stats(va.snapshot(u, back, fit_lag)[k], W[s])
                    b = va.base_index(st.n[0])
                    tg = [j for j in range(b + 1, len(H)) if now.n[0, j] >= 500]
                    if b < 3 or not tg:
                        continue
                    p = production_curve(H[:b + 1].astype(float), st.mean[:, :b + 1], H[np.arange(b + 1, tg[-1] + 1)])[:, np.array(tg) - b - 1]
                    for n, z in (("production", p), ("flat", np.repeat(st.mean[:, [b]], len(tg), 1))):
                        errs.setdefault((fit_lag, true_lag, n, s), []).append(z - now.mean[:, tg])
    rows = []
    for (f, t, n, s), v in errs.items():
        a = np.hstack(v)
        e = a.mean(1)
        lo, hi = q(e[1:], BON)
        rows.append((f, t, n, s, a.shape[1], float(e[0]), lo, hi, 2 * float(e[0]) - hi, float(np.sqrt((a[0] ** 2).mean()))))
    t = pl.DataFrame(rows, orient="row", schema=["fit_lag", "truth_lag", "model", "segment", "cells", "mean_error", "lo", "hi", "basic_lo", "rmse"])
    show("Level error (forecast VTD minus today's mature mean)", t.sort("fit_lag", "truth_lag", "model", "segment"))
    show("Average over segments", t.group_by("fit_lag", "truth_lag", "model").agg(pl.col("mean_error", "rmse").mean()).sort("fit_lag", "truth_lag", "model"))
    # how much of production's growth error is the running-maximum jump at the base
    res = va.run(u, {"production": MODELS["production"]}, reps=0)
    rows = []
    for (s, back, b, h), r in res.items():
        m = va.make_stats(va.snapshot(u, back)[u.segment == s]).mean[0, :IDX[b] + 1]
        rows.append((s, float(r["production"][0] - r["truth"][0]), float(m.max() - m[-1])))
    show("Production growth error, and the part that is the running maximum at the base", pl.DataFrame(rows, orient="row", schema=["segment", "error", "jump"]).group_by("segment").mean().sort("segment"))


# Plasmode: real increments, ages and tails; only mean growth is set. Users move between "changed" and "unchanged" states as observed.
def donors(u):
    x, out = va.snapshot(u, 0), {}
    for s in MAIN:
        v = x[u.segment == s]
        d = np.diff(v, axis=1)
        pools, p = [], np.array([1., 0.])  # everyone starts in state 0 at D7
        means = []
        for j in range(len(H) - 1):
            ok = ~np.isnan(d[:, j])
            if ok.sum() < 100:
                break
            prev = np.nan_to_num(d[:, j - 1]) != 0 if j else np.zeros(len(d), bool)
            pool = [d[ok & (prev == k), j] for k in ((False, True) if j else (False, False))]
            act = np.array([(z != 0).mean() for z in pool])
            tot = np.array([z.mean() for z in pool])
            pools.append(pool)
            means.append((p @ tot, p @ act))
            p = np.array([1 - p @ act, p @ act])
        v7 = v[:, 0][~np.isnan(v[:, 0])]
        out[s] = (pools, np.array(means), v7)
    return out


def plasmode(u, dn, rng, beta, total):
    """beta None = zero growth. `total` = expected D7-to-D120 growth in VTD."""
    val = np.zeros((len(u.observed), len(H)))
    true = np.zeros(len(H) - 1) if beta is None else total * np.array([float(integral(beta, a, b)) for a, b in zip(H[:-1], H[1:])]) / float(integral(beta, 7, 120))
    for s in MAIN:
        ix = np.flatnonzero(u.segment == s)
        pools, means, v7 = dn[s]
        val[ix, 0] = rng.choice(v7, len(ix))
        state = np.zeros(len(ix), bool)
        for j, pool in enumerate(pools):
            z = np.where(state, rng.choice(pool[1], len(ix)), rng.choice(pool[0], len(ix)))
            hit = z != 0
            val[ix, j + 1] = val[ix, j] + z + hit * (true[j] - means[j, 0]) / means[j, 1]
            state = hit
        val[ix, len(pools) + 1:] = val[ix, len(pools)][:, None]
    return va.Users(u.segment, u.observed, val), np.r_[0, np.cumsum(true)]


TASKS = [(None, 0.)] + [(b, g) for g in (10., 20., 40.) for b in (0., .5, 1.)]


def _plasmode(a):
    i, (beta, total), reps = a
    u, rng = va.load_users(), np.random.default_rng([SEED, 77, i])
    u = u.take(np.isin(u.segment, MAIN))
    dn = donors(u)
    c = {"reps": 0, "adopt": 0, "any_lower_loss": 0, "flat_best": 0, "flat_excl0_aurora": 0, "flat_excl0_any": 0, "true_excl0_any": 0, "true_excl0_aurora": 0, "true_excl0_each": 0., "true_basic_each": 0., "right_adopted": 0, "prod_excl0_any": 0, "cov80_pct": [], "cov80_basic": [], "wrong_sign": 0}
    right = {None: "flat", 0.: "linear", .5: "sqrt", 1.: "log"}[beta]
    for r in range(reps):
        x, cum = plasmode(u, dn, rng, beta, total)
        res = va.run(x, MODELS, reps=200, seed=r)
        dec = va.decide(x, MODELS, res, check_users=False)
        L = {m: np.mean([v[0] for v in va.losses(res, m).values()]) for m in CAND + BL}
        sg = {m: va.signed_error(res, m) for m in ("flat", "production", right)}
        ex = {m: [not lo <= 0 <= hi for _, lo, hi in v.values()] for m, v in sg.items()}
        c["reps"] += 1
        c["adopt"] += dec["adopted"].any()
        c["any_lower_loss"] += dec["lower_loss"].any()
        c["flat_best"] += min(L, key=L.get) == "flat"
        c["flat_excl0_aurora"] += ex["flat"][0]
        c["flat_excl0_any"] += any(ex["flat"])
        c["prod_excl0_any"] += any(ex["production"])
        c["true_excl0_any"] += any(ex[right])
        c["true_excl0_each"] += np.mean(ex[right])
        c["true_excl0_aurora"] += ex[right][0]
        c["true_basic_each"] += np.mean([not 2 * e - hi <= 0 <= 2 * e - lo for e, lo, hi in sg[right].values()])
        c["right_adopted"] += right != "flat" and bool(dec.filter(pl.col("model") == right)["adopted"][0])
        c["wrong_sign"] += any(lo > 0 for _, lo, _ in sg["flat"].values())
        for (s, _, b, h), d in res.items():
            g = d["truth"]  # coverage of the observed-growth interval for the known expected growth
            lo, hi = q(g[1:], .8)
            t = cum[IDX[h]] - cum[IDX[b]]
            c["cov80_pct"].append(lo <= t <= hi)
            c["cov80_basic"].append(2 * g[0] - hi <= t <= 2 * g[0] - lo)
    n = c["reps"]
    return {"shape": right, "D7_120_growth": total, "reps": n, **{k: float(np.mean(v)) if isinstance(v, list) else v / n for k, v in c.items() if k != "reps"}}


def lag():
    """Which shapes survive the frozen bias test at each lag (1,000 resamples; results/e7_lag.csv uses 400)."""
    u, rows = va.load_users(), []
    for g in (0, 10, 13, 16, 20):
        res = va.run(u, MODELS, lag=g)
        for m in ("flat", "production", "linear", "sqrt", "log", "activity"):
            iv = {s: v for s, v in va.signed_error(res, m).items()}
            rows.append({"lag": g, "model": m, "fails_in": ", ".join(s for s, (_, lo, hi) in iv.items() if not lo <= 0 <= hi), **{s: round(v[0], 1) for s, v in iv.items()}})
    show("Bias-test failures by lag", pl.DataFrame(rows))


def plasmode_table(reps=100):
    with ProcessPoolExecutor(3) as ex:
        show("Plasmode: share of simulated markets", pl.DataFrame(list(ex.map(_plasmode, [(i, t, reps) for i, t in enumerate(TASKS)]))))


def e2():
    ref = load_ref().filter(pl.col("supported")).sort("horizon_days")
    rows = []
    for (mk, s), g in ref.group_by(["market", "segment"], maintain_order=True):
        d, v, n = (g[c].to_numpy().astype(float) for c in ("horizon_days", "vtd", "ftd_count"))
        if len(d) < 8:
            continue
        # one shape per curve: growth from D7 proportional to the integral of t^-beta, least squares over the whole curve
        grid = np.linspace(-1, 2, 151)
        def fit(dd, vv):
            sse = []
            for b in grid:
                f = integral(b, 7, dd)
                k = (f @ (vv - vv[0])) / (f @ f)
                sse.append(((vv - vv[0] - k * f) ** 2).sum())
            return float(grid[int(np.argmin(sse))])
        mid = d <= 210
        rows.append((mk, s, int(d[-1]), fit(d, v), fit(d[mid], v[mid]), int((np.diff(v) == 0).sum()), int(n[-1]), float(v[-1]), float(np.max(np.diff(v)) / (v[-1] - v[0]))))
    t = pl.DataFrame(rows, orient="row", schema=["market", "segment", "last", "beta_all", "beta_to_D210", "flat_steps", "n_last", "vtd_last", "biggest_jump_share"])
    show("Fitted decay exponent per A/B curve (0 straight, 1 log)", t)
    # winning shape per curve from results/e2_ab.csv logic
    from backtest import e2_ab
    w = e2_ab().group_by("market", "segment", "base", "model").agg(pl.col("log_error").pow(2).mean().sqrt().alias("rmse"), pl.col("horizon").max().alias("to"))
    w = w.sort("rmse").group_by("market", "segment", "base", maintain_order=True).first().sort("base", "market", "segment")
    show("Best shape per curve and base", w.group_by("base", "market", "model").len().sort("base", "market", "model"))
    show("Best shape at base D150, curves reaching D360", w.filter((pl.col("base") == 150) & (pl.col("to") == 360)))
    # can a running maximum over noisy means turn a common sqrt curve into an apparently straight one?
    rng, rows = np.random.default_rng(SEED), []
    grid = np.array([0., .5, 1.])
    f = np.stack([integral(b, 7, H.astype(float)) for b in grid])
    for (mk, s), g in load_ref().sort("horizon_days").group_by(["market", "segment"], maintain_order=True):
        n = g["ftd_count"].to_numpy().astype(float)
        if not n[H == 360][0] >= 500:
            continue
        v = g["vtd"].to_numpy()
        for sd in (150., 400., 1000.):  # per-user sd at D360 in VTD; increments independent, cohorts nested
            step = sd * np.sqrt(np.diff(np.r_[0, H]) / 360)
            for smooth in (False, True):
                truth = v[0] + (v[-1] - v[0]) * f[1] / f[1][-1]
                # nested samples: the increment into h averages over users mature to h
                y = truth + np.cumsum(rng.normal(0, step / np.sqrt(n), (2000, len(H))), 1)
                y = np.maximum.accumulate(y, 1) if smooth else y
                k = H <= 150
                gr = y[:, k][:, -1:] - y[:, :1]
                e = [((y[:, ~k] - y[:, k][:, -1:] - gr * integral(b, 150, H[~k].astype(float)) / float(integral(b, 7, 150))) ** 2).mean(1) for b in grid]
                best = np.argmin(e, 0)
                rows.append((mk, s, int(n[-1]), sd, smooth, *[float((best == i).mean()) for i in range(3)]))
    show("True shape sqrt: share judged linear / sqrt / log, with and without running maximum",
         pl.DataFrame(rows, orient="row", schema=["market", "segment", "n360", "sd", "running_max", "linear", "sqrt", "log"]).group_by("market", "sd", "running_max").agg(pl.col("linear", "sqrt", "log").mean(), pl.len()).sort("sd", "market", "running_max"))


def e3():
    u, rng = va.load_users(), np.random.default_rng(SEED)
    rows = []
    for s in MAIN:
        m = (u.segment == s) & (u.observed >= 133)
        v = u.value[m]
        ch = np.diff(v, axis=1) != 0
        g = v[:, IDX[120]] - v[:, IDX[30]]
        for name, a, gg in (("D7-30 then D30-120", ch[:, :IDX[30]].any(1), g), ("D7-20 then D30-120 (gap)", ch[:, :IDX[20]].any(1), g),
                            ("D90-120 then D7-30 (reversed)", ch[:, IDX[90]], v[:, IDX[30]] - v[:, 0])):
            w = va.weights(len(v), 2000, rng)
            d = (w @ (gg * a)) / (w @ a) - (w @ (gg * ~a)) / (w @ ~a)
            top = int(np.argmax(np.abs(gg)))
            k = np.arange(len(v)) != top
            rows.append((s, name, float(a.mean()), float(gg[a].mean()), float(gg[~a].mean()), float(d[0]), *q(d[1:]), float((gg * a).sum() / gg.sum()), float(np.abs(gg[a]).sum() / np.abs(gg).sum()), float(gg[a & k].mean() - gg[~a & k].mean())))
    show("Growth by early activity", pl.DataFrame(rows, orient="row", schema=["segment", "split", "share", "mean_changed", "mean_unchanged", "diff", "lo95", "hi95", "share_of_net", "share_of_abs", "diff_without_top"]))
    rows = []
    for s in MAIN:
        m = (u.segment == s) & (u.observed >= 163)
        v = u.value[m]
        for name, (a, b, c) in (("30-90 vs 90-150", (30, 90, 150)), ("60-90 vs 90-120", (60, 90, 120)), ("60-90 vs 120-150", (60, 90, 120))):
            d1 = v[:, IDX[b]] - v[:, IDX[a]]
            d2 = v[:, IDX[c]] - v[:, IDX[b]] if name != "60-90 vs 120-150" else v[:, IDX[150]] - v[:, IDX[120]]
            f = lambda w: (w @ d2) / (w @ (d2 != 0)) - (w @ d1) / (w @ (d1 != 0))
            t = f(va.weights(len(v), 4000, rng))
            loo = np.array([f(1. - (np.arange(len(v)) == i)) for i in np.argsort(-np.maximum(np.abs(d1), np.abs(d2)))[:10]])
            k = np.argmax(np.abs(loo - t[0]))
            i = np.argsort(-np.maximum(np.abs(d1), np.abs(d2)))[k]
            t2 = f(va.weights(len(v) - 1, 4000, rng) @ np.delete(np.eye(len(v)), i, 0))
            rows.append((s, name, float(t[0]), *q(t[1:], .95), *q(t[1:], BON), float(t2[0]), *q(t2[1:], .95)))
    show("Value per active user, later minus earlier", pl.DataFrame(rows, orient="row", schema=["segment", "windows", "diff", "lo95", "hi95", "lo98.75", "hi98.75", "without_top", "wt_lo95", "wt_hi95"]))


def e4():
    u = va.load_users()
    cells, summ = e4_cohort(u)
    show("As published", summ)
    t = cells.with_columns(((pl.col("hi90") - pl.col("lo90")) / 3.29).alias("se"))
    p = t.pivot(on="estimator", index=["segment", "days_back", "horizon"], values="error")
    show("Absolute error wins against the mature mean", p.group_by("segment").agg(*[(pl.col(c).abs() < pl.col("mature mean").abs()).sum().alias(c) for c in ("paired increments", "reweighted by early activity")], pl.len()).sort("segment"))
    rows = []
    for i in [None, *va.influential(u)]:
        _, z = e4_cohort(u if i is None else drop(u, i), reps=60)
        rows.append((i, "" if i is None else str(u.segment[i]), *z["loss"].to_list()))
    d = pl.DataFrame(rows, orient="row", schema=["user", "segment", "mature", "paired", "reweighted"])
    show("Estimators after removing each influential user (60 resamples)", d.select((pl.col("paired") < pl.col("mature")).sum().alias("paired_better"), (pl.col("reweighted") < pl.col("mature")).sum().alias("reweighted_better"), pl.len(), pl.col("paired").min().alias("paired_min"), pl.col("paired").max().alias("paired_max"), pl.col("mature").min().alias("mature_min"), pl.col("mature").max().alias("mature_max")))


def e6():
    ref = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in load_ref().filter(pl.col("supported")).to_dicts()}
    segs, rows = ["aurora", "dune", "ember", "iris"], []
    for h in (90, 120, 150, 180, 210):
        a, b = (np.array([np.log(ref[(m, s, h)] / ref[(m, s, 30)]) for s in segs]) for m in "AB")
        rest = lambda x: (x.sum() - x) / 3
        for n, e1_, e2_ in (("direct", a - b, b - a), ("steepness", a + rest(b - a) - b, b + rest(a - b) - a), ("target average", rest(b) - b, rest(a) - a)):
            rows.append((h, n, float(np.exp(np.abs(e1_).mean())), float(np.exp(np.abs(e2_).mean())), bool(np.allclose(np.abs(e1_), np.abs(e2_))), int((np.abs(e1_) < np.abs(b - a)).sum()), int((np.abs(e2_) < np.abs(b - a)).sum())))
    t = pl.DataFrame(rows, orient="row", schema=["horizon", "method", "A_to_B", "B_to_A", "same_abs_error", "wins_vs_direct_AB", "wins_vs_direct_BA"])
    show("Transfer error factors by direction", t)
    show("Mean over horizons", t.group_by("method").agg(pl.col("A_to_B", "B_to_A").log().mean().exp()).sort("method"))
    d = {s: [float(np.log(ref[("B", s, h)] / ref[("B", s, 30)]) - np.log(ref[("A", s, h)] / ref[("A", s, 30)])) for h in (90, 120, 150, 180, 210)] for s in segs}
    show("B-minus-A log steepness (the only four independent numbers per horizon)", pl.DataFrame({"horizon": [90, 120, 150, 180, 210], **d}))


def e8():
    u = va.load_users()
    res = va.run(u, MODELS)
    rows = []
    for k, r in res.items():
        for m in MODELS:
            e = r[m] - r["truth"]
            lo, hi = q(e[1:], .8)
            rows.append((k[0], k[1], m, bool(lo <= 0 <= hi), bool(2 * e[0] - hi <= 0 <= 2 * e[0] - lo)))
    t = pl.DataFrame(rows, orient="row", schema=["segment", "back", "model", "pct", "basic"])
    show("Backtest coverage of 80% intervals", t.group_by("model", maintain_order=True).agg(pl.col("pct", "basic").mean()))
    show("By segment, basic", t.pivot(on="segment", index="model", values="basic", aggregate_function="mean"))


def classes():
    m = pl.read_csv("results/reliability_map.csv", infer_schema_length=None)
    show("Counts", m["class"].value_counts(sort=True))
    show("Officially supported but not observed", m.filter((pl.col("official_n") >= 500) & (pl.col("class") != "Observed estimate")).select("segment", "horizon", "official_n", "settled_n", "official_mean", "class"))
    o = m.filter(pl.col("class") == "Observed estimate")
    show("Observed cells: interval includes zero / fragile / top user holds over half the variance", o.group_by("segment").agg(pl.len(), ((pl.col("lo90") < 0) & (pl.col("hi90") > 0)).sum().alias("ci_has_zero"), pl.col("fragile").sum(), (pl.col("top_user_variance_share") > .5).sum().alias("top_over_half")).sort("segment"))
    c = pl.read_csv("results/e1_cells.csv").group_by("segment").agg((pl.col("horizon") - pl.col("base")).max().alias("tested_lead"))
    b = o.group_by("segment").agg(pl.col("horizon").max().alias("base"))
    x = m.filter(pl.col("class") == "Conditional scenario").join(b, on="segment").join(c, on="segment").with_columns(lead=pl.col("horizon") - pl.col("base"))
    show("Scenarios beyond the lead actually tested in that segment", x.filter(pl.col("lead") > pl.col("tested_lead")).select("segment", "horizon", "lead", "tested_lead", "ref_A", "ref_B", "reason"))
    u, rng, rows = va.load_users(), np.random.default_rng(SEED), []
    x0 = va.snapshot(u, 0)
    ref = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in load_ref().filter(pl.col("supported")).to_dicts()}
    for s in ("ember", "fjord"):
        for h in (30, 60, 90, 120):
            v = x0[u.segment == s][:, IDX[h]]
            v = v[~np.isnan(v)]
            if len(v) < 60:
                continue
            z = (va.weights(len(v), 4000, rng) @ v) / len(v)
            rows.append((s, h, len(v), float(z[0]), *q(z[1:], .95), ref.get(("A", s, h)), ref.get(("B", s, h))))
    show("Ember and fjord: Market C settled mean against the reference curves", pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n", "mean", "lo95", "hi95", "A", "B"], infer_schema_length=None))


if __name__ == "__main__":
    {"e1": e1, "level": level, "plasmode": plasmode_table, "e2": e2, "e3": e3, "e4": e4, "e6": e6, "e8": e8, "classes": classes, "lag": lag}[sys.argv[1]](*map(int, sys.argv[2:]))
