"""Decision review, agent B: registered experiments X1 and X2, then arithmetic for the proposals in agent_b_findings.md.

Post hoc; cannot change the frozen adoption result.

Usage: uv run python research/agent_b.py
"""
import numpy as np
import polars as pl

import validation as va
from common import HORIZONS, ROOT, SEED, load_ref
from models import MODELS

H, IDX = va.H, {h: i for i, h in enumerate(HORIZONS)}
REF = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in load_ref().filter(pl.col("supported")).to_dicts()}
BASELINES = ["flat", "log", "linear", "production"]
ANCHORED = [f"{k}_{m}" for k in ("add", "prop") for m in ("A", "B", "avg")]
TOP_USER = "user_04812"


def anchored(kind, markets):
    """Reference growth from the base. NaN where a reference cell is unsupported, or proportional with a level <= 0."""
    def f(st, base, s, targets):
        b, level = base[s], st[s].mean[:, base[s]]
        parts = []
        for m in markets:
            r0 = REF.get((m, s, HORIZONS[b]), np.nan)
            r1 = np.array([REF.get((m, s, HORIZONS[j]), np.nan) for j in targets])
            if kind == "add":
                parts.append(np.tile(r1 - r0, (len(level), 1)))
            else:
                parts.append(np.where(level > 0, level, np.nan)[:, None] * (r1 / r0 - 1))
        return np.mean(parts, axis=0)  # average needs both markets
    return f


def x1():
    u = va.load_users()
    ids = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")["user_id"].to_numpy()
    models = {m: MODELS[m] for m in BASELINES} | {f"{k}_{n}": anchored(k, ms) for k in ("add", "prop") for n, ms in (("A", "A"), ("B", "B"), ("avg", "AB"))}
    rows, cells = [], []
    for label, keep in (("all users", np.ones(len(ids), bool)), (f"without {TOP_USER}", ids != TOP_USER)):
        res = va.run(u.take(keep), models)
        for (s, back, b, h), r in res.items():
            level = va.make_stats(va.snapshot(u.take(keep), back)[u.take(keep).segment == s]).mean[0, IDX[b]]
            cells.append({"sample": label, "segment": s, "days_back": back, "base": b, "horizon": h, "base_level": float(level),
                          "truth": float(r["truth"][0]), "truth_se": float(r["truth"][1:].std()), **{m: float(r[m][0]) for m in models}})
        for s in va.MAIN + ["all"]:
            for m in ANCHORED:
                ks = [k for k, r in res.items() if s in (k[0], "all") and np.isfinite(r[m][0])]
                row = {"sample": label, "segment": s, "predictor": m, "cells": len(ks), "cutoffs": len({(k[0], k[1]) for k in ks}),
                       "distinct_base_horizon": len({(k[0], *k[2:]) for k in ks}), "distinct_target_horizons": len({(k[0], k[3]) for k in ks})}
                if ks:
                    err = {n: np.array([res[k][n] - res[k]["truth"] for k in ks]) for n in [m] + BASELINES}
                    rmse = {n: np.sqrt(np.mean(e ** 2, axis=0)) for n, e in err.items()}
                    row |= {"rmse": float(rmse[m][0]), "mean_error": float(err[m][:, 0].mean())}
                    row |= {f"rmse_{n}": float(rmse[n][0]) for n in BASELINES} | {f"mean_error_{n}": float(err[n][:, 0].mean()) for n in BASELINES}
                    d = (rmse[m] - rmse["flat"])[1:]
                    d = d[np.isfinite(d)]
                    row |= {"share_resamples_below_flat": float((d < 0).mean()), "below_flat": bool(rmse[m][0] < rmse["flat"][0])}
                rows.append(row)
    return pl.DataFrame(rows, infer_schema_length=None), pl.DataFrame(cells, infer_schema_length=None)


def x2(reps=10_000, min_users=100):
    u, rng, rows = va.load_users(), np.random.default_rng(SEED), []
    x0 = va.snapshot(u, 0, 0)  # official maturity
    for s in ("ember", "fjord"):
        x = x0[u.segment == s]
        w = va.weights(len(x), reps, rng)
        for j, h in enumerate(HORIZONS):
            ok = ~np.isnan(x[:, j])
            if ok.sum() < min_users:
                continue
            boot = (w[1:] @ np.nan_to_num(x[:, j])) / (w[1:] @ ok.astype(float))
            v = x[ok, j]
            top = np.abs(v - v.mean()).argmax()
            lo, hi = np.quantile(boot, [.05, .95])
            for m in "AB":
                r = REF.get((m, s, h))
                if r is None:
                    continue
                rows.append({"segment": s, "horizon": h, "n": int(ok.sum()), "market": m, "c_mean": float(v.mean()), "reference": r,
                             "difference": float(v.mean() - r), "lo90": float(lo - r), "hi90": float(hi - r), "width90": float(hi - lo),
                             "difference_without_top_user": float(np.delete(v, top).mean() - r), "top_user_vtd": float(v[top]),
                             "excludes_zero": bool(lo > r or hi < r), "wider_than_reference": bool(hi - lo > abs(r))})
    return pl.DataFrame(rows)


def paired(x, j0, j, w):
    """Market C growth between two horizons for the same users: (users, mean, lo90, hi90)."""
    ok = ~np.isnan(x[:, j])
    if ok.sum() < 100:
        return {}
    d = np.where(ok, np.nan_to_num(x[:, j]) - np.nan_to_num(x[:, j0]), 0.0)
    g = (w @ d) / (w @ ok.astype(float))
    return {"paired_n": int(ok.sum()), "paired_growth": float(g[0]), "paired_lo90": float(np.quantile(g[1:], .05)), "paired_hi90": float(np.quantile(g[1:], .95))}


TEXT = {
    ("aurora", "conditional"): ("Official D180 mean plus Market A's growth after D180", "Growth after D180 equals Market A's in VTD", "A's growth from D180 comes as its users fall from 6,622 to 648; if it is noise, growth is nearer zero. If B is right, D210 is about 57"),
    ("aurora", "scenario"): ("Between no growth and Market A's growth to D240, from the official or settled level", "Growth stops somewhere between D180 and D240", "Market A is a fitted line from D270, so nothing observed covers this horizon"),
    ("borealis", "scenario"): ("D150 mean, official or settled, flat or plus Market A's growth", "The D150 level is right", "One user moves the D150 level from 22 to -4, so even the sign is unknown"),
    ("cobalt", "scenario"): ("D150 mean held flat, official or settled", "The D150 level is right", "One user moves the D150 level from 7 to -38; settled users give 7"),
    ("dune", "conditional"): ("Official D210 mean plus Market A's growth after D210", "Growth after D210 equals Market A's in VTD", "One user holds 11 VTD of the D210 level. If B is right, D360 is about 66"),
    ("ember", "conditional"): ("Market C's own official mean", "380 to 393 users are enough for planning although the threshold is 500", "One large win or loss; the interval often includes zero"),
    ("ember", "scenario"): ("Market A and B's own values, the same growth from Market C's D120 mean, and no growth", "Later growth resembles A or B", "Market C's D90 mean is already below both references"),
    ("fjord", "scenario"): ("Market B's own value, the same growth from Market C's D60 mean, and no growth", "Fjord behaves as in Market B", "One reference market; Market C's interval is wider than the reference"),
}
BLANK = {
    "aurora": "more than 100 days past D180, the longest lead tested, and Market A is extrapolated",
    "borealis": "Market A has under 500 users or is extrapolated, and the Market C level has no reliable sign",
    "cobalt": "past the longest tested lead (70 days), and Market A's cobalt curve is extrapolated after D60",
    "fjord": "Market B jumps from 67.96 to 147.19 between D330 and D360, on 549 users",
    "grove": "71 users in Market C, and Market A never has more than 113",
    "harbor": "19 users in Market C; removing one changes the D7 mean from -18 to 3, so Market B cannot be checked",
}


def status(s, h):
    if s in ("grove", "harbor") or (s, h) == ("fjord", 360):
        return "unavailable"
    if s == "dune" or (s == "aurora" and h <= 240) or (s == "ember" and h <= 60):
        return "conditional"
    last = {"aurora": 270, "borealis": 270, "cobalt": 210}.get(s, 360)
    return "scenario" if h <= last else "unavailable"


def proposals(reps=4000):
    u, rng, rows = va.load_users(), np.random.default_rng(SEED), []
    off, settled = va.snapshot(u, 0, 0), va.snapshot(u, 0)
    for s in sorted(np.unique(u.segment)):
        x, y = off[u.segment == s], settled[u.segment == s]
        w = va.weights(len(x), reps, rng)
        n, ns = (~np.isnan(x)).sum(0), (~np.isnan(y)).sum(0)
        boot = lambda j: (w @ np.nan_to_num(x[:, j])) / (w @ (~np.isnan(x[:, j])).astype(float))
        b, bs = va.base_index(n), va.base_index(ns)
        a = b if b >= 0 else int(np.flatnonzero(n >= 100)[-1]) if s in ("ember", "fjord") else None  # small segments: last horizon with 100 users, as in X2
        for j, h in enumerate(HORIZONS):
            if n[j] >= 500:
                continue
            st = status(s, h)
            r = {"segment": s, "horizon": h, "proposal": st, "value": None, "range_lo": None, "range_hi": None, "official_n": int(n[j]),
                 "official_mean": float(np.nanmean(x[:, j])) if n[j] else None, "anchor_horizon": None, "anchor_level": None, "reference_A": REF.get(("A", s, h)), "reference_B": REF.get(("B", s, h)),
                 "anchored_flat": None, "anchored_A": None, "anchored_B": None, "settled_anchored_A": None, "settled_anchored_B": None, "paired_n": None, "paired_growth": None, "paired_lo90": None, "paired_hi90": None}
            if a is not None and j > a:
                m = boot(a)
                r |= {"anchor_horizon": HORIZONS[a], "anchor_level": float(m[0]), "anchored_flat": float(m[0])} | paired(x, a, j, w)
                for k in "AB":
                    r0, r1 = REF.get((k, s, HORIZONS[a])), REF.get((k, s, h))
                    if r0 is not None and r1 is not None:
                        r[f"anchored_{k}"] = float(m[0] + r1 - r0)
                    if bs >= 0 and r1 is not None and (k, s, HORIZONS[bs]) in REF:
                        r[f"settled_anchored_{k}"] = float(np.nanmean(y[:, bs]) + r1 - REF[(k, s, HORIZONS[bs])])
            if st == "conditional" and s == "ember":
                m = boot(j)
                r |= {"value": float(m[0]), "range_lo": float(np.quantile(m[1:], .05)), "range_hi": float(np.quantile(m[1:], .95))}
            elif st == "conditional":  # range: 90% interval of the anchor, from no growth to Market A's growth
                r |= {"value": r["anchored_A"], "range_lo": float(np.quantile(m[1:], .05)), "range_hi": float(np.quantile(m[1:], .95) + r["anchored_A"] - m[0])}
            elif st == "scenario":  # lowest and highest point estimate; sampling error is not included
                e = [r[k] for k in ("anchored_flat", "anchored_A", "anchored_B", "settled_anchored_A")]
                if b >= 0:
                    e += [float(np.nanmean(y[:, bs])), float(np.nanmean(y[:, a]))]
                    e += [float(m[0] + REF[("A", s, 240)] - REF[("A", s, 180)])] if s == "aurora" else []
                else:
                    e += [r["reference_A"], r["reference_B"], r["official_mean"] if n[j] >= 100 else None]
                e = [v for v in e if v is not None]
                r |= {"range_lo": min(e), "range_hi": max(e)}
            method, assume, wrong = TEXT.get((s, st), (None, None, None))
            rows.append(r | {"method": method, "assumption": assume, "what_would_make_it_wrong": wrong, "reason_unavailable": BLANK.get(s) if st == "unavailable" else None})
    return pl.DataFrame(rows, infer_schema_length=None)


if __name__ == "__main__":
    x1()[0].write_csv(ROOT / "results/x1_anchored.csv", float_precision=4)
    x2().write_csv(ROOT / "results/x2_small_segments.csv", float_precision=4)
    p = proposals()
    p.write_csv(ROOT / "results/agent_b_proposals.csv", float_precision=4)
    print(p.group_by("segment", "proposal").agg(pl.col("horizon").min().alias("from"), pl.col("horizon").max().alias("to"), pl.len()).sort("segment", "from"))
