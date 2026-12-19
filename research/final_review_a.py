"""Final review A: retrospective audit of the six planning estimates. No new candidate, no rule change.

Writes results/review_a_*.csv. Usage: uv run python research/final_review_a.py
"""
import numpy as np
import polars as pl

import validation as va
from common import HORIZONS, ROOT, SEED, load_ref
from models import MODELS

H, IDX = va.H, {h: i for i, h in enumerate(HORIZONS)}
OUT, TOL = ROOT / "results", (2, 5, 10, 15, 20, 30)
REF = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in load_ref().filter(pl.col("supported")).to_dicts()}
PREDICTORS = ["flat", "log", "linear", "production", "market_A", "market_B"]
SIX = [("aurora", 210), ("aurora", 240), ("dune", 240), ("dune", 270), ("dune", 300), ("dune", 330)]
ORIGIN = {"aurora": 180, "dune": 210}


def same_user_k(x, b, w=None):
    """Growth per unit of log age, as recommend.py computes it: users present at the origin, D7 to origin."""
    ok = ~np.isnan(x[:, b])
    w = np.ones((1, len(x))) if w is None else w
    return (w[:, ok] @ (x[ok, b] - x[ok, 0])) / w[:, ok].sum(1) / np.log(H[b] / H[0])


def growth_tests(u, res):
    """The 37 registered tests: growth error for each predictor, plus the same log rule with recommend.py's own k and the level error."""
    today, rows = va.snapshot(u, 0), []
    for (s, back, b, h), r in res.items():
        m, i, j = u.segment == s, IDX[b], IDX[h]
        past, now = va.snapshot(u, back)[m], today[m]
        truth, ok = float(r["truth"][0]), ~np.isnan(now[:, j])
        d = now[ok, j] - now[ok, i]
        top = np.abs(d - d.mean()).argmax()
        g = {p: float(r[p][0]) for p in PREDICTORS[:4]} | {f"market_{k}": REF[(k, s, h)] - REF[(k, s, b)] if (k, s, h) in REF and (k, s, b) in REF else None for k in "AB"}
        start, level = float(np.nanmean(past[:, i])), float(now[ok, j].mean())
        rows.append({"segment": s, "days_back": back, "origin": b, "target": h, "lead": h - b, "true_growth": truth, "true_growth_se": float(r["truth"][1:].std()),
                     "n_forecast": int((~np.isnan(past[:, i])).sum()), "n_truth": int(ok.sum()),
                     **{f"err_{p}": None if v is None else v - truth for p, v in g.items()},
                     "err_log_recommend_k": float(same_user_k(past, i)[0] * np.log(h / b)) - truth,
                     "level_err_flat": start - level, "level_err_log": start + g["log"] - level,
                     "true_growth_without_top_mover": float(np.delete(d, top).mean())})
    return pl.DataFrame(rows, infer_schema_length=None).sort("segment", "origin", "target")


def rmse(v):
    v = v.drop_nulls()
    return float(np.sqrt((v ** 2).mean())) if len(v) else None


def splits(t):
    """RMSE and mean error, overall and by lead, origin and target. Descriptive: the tests overlap."""
    rows = []
    for s in ("aurora", "dune"):
        d = t.filter(pl.col("segment") == s)
        for by in (None, "lead", "origin", "target"):
            for v in [None] if by is None else sorted(d[by].unique()):
                g = d if by is None else d.filter(pl.col(by) == v)
                rows.append({"segment": s, "split": by or "all", "value": v, "tests": g.height, "origins": g["origin"].n_unique(), "targets": g["target"].n_unique()}
                            | {f"rmse_{p}": rmse(g[f"err_{p}"]) for p in PREDICTORS + ["log_recommend_k"]} | {f"mean_err_{p}": g[f"err_{p}"].mean() for p in ("flat", "log")} | {f"level_rmse_{p}": rmse(g[f"level_err_{p}"]) for p in ("flat", "log")})
        g = d.filter(pl.col("target") < d["target"].max())
        rows.append({"segment": s, "split": "without latest target", "tests": g.height, "origins": g["origin"].n_unique(), "targets": g["target"].n_unique()} | {f"rmse_{p}": rmse(g[f"err_{p}"]) for p in PREDICTORS + ["log_recommend_k"]})
    return pl.DataFrame(rows, infer_schema_length=None)


def overlap(u, res):
    """Per pair of tests in a segment: shared truth users and bootstrap correlation of log errors."""
    today, rows = va.snapshot(u, 0), []
    for s in ("aurora", "dune"):
        keys = [k for k in res if k[0] == s]
        E = np.array([(res[k]["log"] - res[k]["truth"])[1:] for k in keys])
        C = np.corrcoef(E)
        for a in range(len(keys)):
            for c in range(a + 1, len(keys)):
                A, B = (~np.isnan(today[u.segment == s][:, IDX[keys[x][3]]]) for x in (a, c))
                span = max(0, min(keys[a][3], keys[c][3]) - max(keys[a][2], keys[c][2]))
                rows.append({"segment": s, "test_1": f"D{keys[a][2]}-D{keys[a][3]}", "test_2": f"D{keys[c][2]}-D{keys[c][3]}", "shared_truth_users_of_smaller": float((A & B).sum() / min(A.sum(), B.sum())),
                             "shared_outcome_days": int(span), "error_correlation": float(C[a, c])})
    return pl.DataFrame(rows)


def coverage(t, r):
    """Historical evidence for each planning estimate, with strict and loose comparability."""
    rows = []
    for s, h in SIX:
        o, d = ORIGIN[s], t.filter(pl.col("segment") == s)
        lead = h - o
        same = d.filter(pl.col("lead") == lead)
        c = r.filter((pl.col("segment") == s) & (pl.col("horizon") == h)).row(0, named=True)
        row = {"segment": s, "origin": o, "target": h, "lead": lead, "recommended": c["recommended"], "tests_same_lead": same.height,
               "origins_same_lead": ", ".join(f"D{x}" for x in sorted(same["origin"].unique())), "distinct_origins": same["origin"].n_unique(), "distinct_targets": same["target"].n_unique(),
               "tests_same_or_later_origin": d.filter(pl.col("origin") >= o).height, "tests_same_lead_and_origin": same.filter(pl.col("origin") >= o).height,
               "oldest_origin_tested": d["origin"].max(), "latest_target_tested": d["target"].max(), "days_past_latest_tested_target": h - d["target"].max(),
               "errors_by_test": "; ".join(f"D{x['origin']}-D{x['target']}: log {x['err_log']:+.1f}, flat {x['err_flat']:+.1f}" for x in same.to_dicts()),
               "log_closer_than_flat": int((same["err_log"].abs() < same["err_flat"].abs()).sum())}
        rows.append(row | {f"rmse_{p}": rmse(same[f"err_{p}"]) for p in PREDICTORS})
    return pl.DataFrame(rows, infer_schema_length=None)


def sensitivity(u, r, reps=4000):
    """One change at a time. Components overlap and must not be added."""
    rng, off, settled, rows = np.random.default_rng(SEED), va.snapshot(u, 0, 0), va.snapshot(u, 0), []
    for s, h in SIX:
        m, o = u.segment == s, IDX[ORIGIN[s]]
        x, y = off[m], settled[m]
        c = r.filter((pl.col("segment") == s) & (pl.col("horizon") == h)).row(0, named=True)
        L = np.log(h / ORIGIN[s])
        w = va.weights(len(x), reps, rng)
        ok = ~np.isnan(x[:, o])
        start = (w @ np.nan_to_num(x[:, o])) / (w @ ok.astype(float))
        k = same_user_k(x, o, w)
        est = start + k * L
        q = lambda z: [float(v) for v in np.quantile(z[1:], [.05, .95])]
        assert abs(est[0] - c["recommended"]) < 1e-3
        v, i0 = x[ok], x[ok, 0]
        loo = (v[:, o].sum() - v[:, o]) / (len(v) - 1) + ((v[:, o] - i0).sum() - (v[:, o] - i0)) / (len(v) - 1) / np.log(H[o] / H[0]) * L
        step = float(np.nanmean(x[:, 0]) + sum(np.nanmean(x[:, j] - x[:, j - 1]) for j in range(1, o + 1)))
        kc = (step - float(np.nanmean(x[:, 0]))) / np.log(H[o] / H[0])       # chained steps: the k the backtest scored
        bs = va.base_index((~np.isnan(y)).sum(0))
        ks = sum(np.nanmean(y[:, j] - y[:, j - 1]) for j in range(1, bs + 1)) / np.log(H[bs] / H[0])
        alt = [z for z in (c["if_flat"], c["if_slowing"], c["if_straight"], c["if_grows_like_A"]) if z is not None]
        row = {"segment": s, "target": h, "recommended": float(est[0]), "range_low": c["range_low"], "range_high": c["range_high"],
               "start_mean": float(start[0]), "start_lo90": q(start)[0], "start_hi90": q(start)[1], "log_growth": float(k[0] * L), "log_growth_lo90": q(k * L)[0], "log_growth_hi90": q(k * L)[1],
               "estimate_lo90_if_log_is_true": q(est)[0], "estimate_hi90_if_log_is_true": q(est)[1],
               "if_flat": c["if_flat"], "if_straight": c["if_straight"], "if_grows_like_A": c["if_grows_like_A"], "if_grows_like_B": c["if_grows_like_B"], "production": c["production_baseline"],
               "growth_span_without_B": max(alt) - min(alt), "without_most_influential_user": float(loo[np.abs(loo - est[0]).argmax()]),
               "start_from_chained_steps": step + float(k[0] * L), "growth_with_backtested_k": float(kc * L), "frozen_origin": int(H[bs]), "frozen_settled_log_value": float(np.nanmean(y[:, bs]) + ks * np.log(h / H[bs]))}
        j = IDX[h]
        late = ~np.isnan(x[:, j])
        row |= {"own_n_at_target": int(late.sum())}
        if late.sum() >= 100:      # same people at both ages
            d = np.where(late, np.nan_to_num(x[:, j]) - np.nan_to_num(x[:, o]), 0)
            g = (w @ d) / (w @ late.astype(float))
            z = d[late]
            row |= {"own_mean_at_target": float(x[late, j].mean()), "own_lo90": c["lo90"], "own_hi90": c["hi90"], "same_people_at_origin": float(x[late, o].mean()), "paired_growth": float(g[0]), "paired_lo90": q(g)[0], "paired_hi90": q(g)[1],
                    "paired_growth_without_top_mover": float(np.delete(z, np.abs(z - z.mean()).argmax()).mean()), "top_mover_change": float(z[np.abs(z - z.mean()).argmax()])}
        rows.append(row)
    return pl.DataFrame(rows, infer_schema_length=None)


def tolerance_both(r):
    """Half-width against the farthest endpoint, with and without the one-user filter the published table applies to observed cells."""
    d = r.filter(pl.col("recommended").is_not_null()).with_columns(
        half=(pl.col("range_high") - pl.col("range_low")) / 2, far=pl.max_horizontal(pl.col("range_high") - pl.col("recommended"), pl.col("recommended") - pl.col("range_low")),
        shift=(pl.col("official_mean") - pl.col("mean_without_top_user")).abs())
    rows = []
    for c in TOL:
        row = {"tolerance_vtd": c}
        for name, st in (("observed", "Observed"), ("planning", "Planning estimate")):
            g = d.filter(pl.col("status") == st)
            for how in ("half", "far"):
                row[f"{name}_{how}"] = g.filter(pl.col(how) <= c).height
                if name == "observed":
                    row[f"{name}_{how}_and_one_user"] = g.filter((pl.col(how) <= c) & (pl.col("shift") <= c)).height
        rows.append(row)
    return pl.DataFrame(rows), d.select("segment", "horizon", "status", "recommended", "range_low", "range_high", "half", "far", "shift")


def if_scenario(r):
    """Range each of the six would get from recommend.py's existing scenario formula (policy C), beside its present range."""
    rows = []
    for s, h in SIX:
        c, o = (r.filter((pl.col("segment") == s) & (pl.col("horizon") == x)).row(0, named=True) for x in (h, ORIGIN[s]))
        cases = [c[k] for k in ("if_flat", "if_slowing", "if_straight", "if_grows_like_A", "if_grows_like_B") if c[k] is not None]
        lo, hi = [*cases, o["lo90"]], [*cases, o["hi90"] + max(cases) - o["official_mean"]]
        own = c["lo90"] is not None
        rows.append({"segment": s, "horizon": h, "cases_low": min(cases), "cases_high": max(cases), "present_low": c["range_low"], "present_high": c["range_high"], "start_based_low": min(lo), "start_based_high": max(hi),
                     "existing_formula_low": min([*lo, c["lo90"]] if own else lo), "existing_formula_high": max([*hi, c["hi90"]] if own else hi)})
    return pl.DataFrame(rows, infer_schema_length=None)


def main():
    u, r = va.load_users(), pl.read_csv(OUT / "recommendation.csv", infer_schema_length=None)
    res = va.run(u, {m: MODELS[m] for m in PREDICTORS[:4]})
    t = growth_tests(u, res)
    saved = pl.read_csv(OUT / "e1_cells.csv").filter(pl.col("model") == "log").select("segment", "days_back", pl.col("horizon").alias("target"), "error")
    assert np.abs((j := t.join(saved, on=["segment", "days_back", "target"]))["err_log"] - j["error"]).max() < 1e-4 and j.height == 37
    tol, cells = tolerance_both(r)
    tables = {"tests": t, "splits": splits(t), "overlap": overlap(u, res), "coverage": coverage(t, r), "sensitivity": sensitivity(u, r), "if_scenario": if_scenario(r), "tolerance": tol, "tolerance_cells": cells}
    for n, d in tables.items():
        d.write_csv(OUT / f"review_a_{n}.csv", float_precision=4)
    return tables


if __name__ == "__main__":
    main()
