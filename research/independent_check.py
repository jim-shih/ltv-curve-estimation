"""Independent reimplementation of the Market C growth backtest. Run: uv run python research/independent_check.py"""
from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
H = np.array([7, 14, 20, 30, 40, 50, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360])
SEGMENTS = ["aurora", "borealis", "cobalt", "dune"]
CUTOFFS = [30, 60, 90, 120]
LAG, SUPPORT, ACTIVITY_MIN, SEED, N_BOOT = 13, 500, 200, 777001, 1000
MODELS = ["flat", "production", "linear", "sqrt", "log", "activity"]

users = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
VALUES = [f"vtd_d{h}" for h in H]


def arrays(segment):
    d = users.filter(pl.col("segment") == f"segment_{segment}")
    return d["days_observed"].to_numpy(), d.select(VALUES).to_numpy()


def is_settled(days, k):
    return (days[:, None] - k - LAG) >= H[None, :]


def integral(t0, t1, beta):
    if abs(beta - 1) < 1e-12:
        return np.log(t1 / t0)
    p = 1 - beta
    return (t1**p - t0**p) / p


def production_levels(h_fit, means, h_all):
    top = np.maximum.accumulate(means)
    slope, intercept = np.polyfit(h_fit, top, 1)
    out, last = [], top[-1]
    for h in h_all:
        last = max(last, intercept + slope * h, 0.0)
        out.append(last)
    return np.array(out)


def cutoff_state(segment, k):
    days, v = arrays(segment)
    s = is_settled(days, k)
    n = s.sum(0)
    run = 0
    while run < len(H) and n[run] >= SUPPORT:
        run += 1
    means = np.array([v[s[:, j], j].mean() if n[j] else np.nan for j in range(len(H))])
    inc, act = np.full(len(H), np.nan), np.full(len(H), np.nan)
    for j in range(1, len(H)):
        if n[j]:
            diff = v[s[:, j], j] - v[s[:, j], j - 1]
            inc[j], act[j] = diff.mean(), (diff != 0).mean()
    return dict(n=n, run=run, means=means, inc=inc, act=act)


def fit_beta(states):
    """Pooled log-activity regression with one intercept per segment; segments need a base."""
    rows, y = [], []
    for i, seg in enumerate(SEGMENTS):
        st = states[seg]
        for j in range(1, st["run"]):
            if st["n"][j] >= ACTIVITY_MIN and st["act"][j] > 0:
                dummies = [float(i == m) for m in range(len(SEGMENTS))]
                rows.append(dummies + [-np.log((H[j] + H[j - 1]) / 2), np.log(H[j] - H[j - 1])])
                y.append(np.log(st["act"][j]))
    coef = np.linalg.lstsq(np.array(rows), np.array(y), rcond=None)[0]
    return float(np.clip(coef[4], 0, 2)), float(coef[4]), len(y)


def main():
    out = ROOT / "results"
    # official counts, strict maturity
    rows = []
    for seg in sorted(users["segment"].unique()):
        days = users.filter(pl.col("segment") == seg)["days_observed"].to_numpy()
        rows += [dict(segment=seg[8:], h=int(h), official_n=int((days >= h).sum()),
                      settled_n=int((days - LAG >= h).sum())) for h in H]
    pl.DataFrame(rows).write_csv(out / "independent_counts.csv")

    rng = np.random.default_rng(SEED)
    rows, betas = [], []
    today = {}
    for seg in SEGMENTS:
        days, v = arrays(seg)
        s = is_settled(days, 0)
        w = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), size=N_BOOT).astype(float)
        today[seg] = (v, s, w)
    for k in CUTOFFS:
        states = {seg: cutoff_state(seg, k) for seg in SEGMENTS}
        beta, raw, used = fit_beta(states)
        betas.append(dict(cutoff=k, beta=beta, beta_unclipped=raw, intervals=used))
        for seg in SEGMENTS:
            st = states[seg]
            if st["run"] < 4:
                continue
            b = st["run"] - 1
            v, s, w = today[seg]
            targets = [j for j in range(b + 1, len(H)) if s[:, j].sum() >= SUPPORT]
            if not targets:
                continue
            grown = st["inc"][1 : b + 1].sum()
            path = production_levels(H[: b + 1], st["means"][: b + 1], H[b + 1 : targets[-1] + 1])
            for j in targets:
                m = s[:, j]
                diff = v[m, j] - v[m, b]
                boot = (w[:, m] @ diff) / w[:, m].sum(1)
                truth, se = diff.mean(), boot.std(ddof=1)
                level_truth = v[m, j].mean()
                pred = {"flat": 0.0, "production": path[j - b - 1] - st["means"][b]}
                for name, be in [("linear", 0.0), ("sqrt", 0.5), ("log", 1.0), ("activity", beta)]:
                    pred[name] = grown * integral(H[b], H[j], be) / integral(H[0], H[b], be)
                level_boot = (w[:, m] @ v[m, j]) / w[:, m].sum(1)
                for name in MODELS:
                    e = pred[name] - truth
                    le = st["means"][b] + pred[name] - level_truth
                    rows.append(dict(cutoff=k, segment=seg, base=int(H[b]), h=int(H[j]), n=int(m.sum()),
                                     model=name, truth=truth, se=se, pred=pred[name], error=e, loss=(e / se) ** 2,
                                     level_truth=level_truth, level_se=level_boot.std(ddof=1), level_error=le,
                                     level_loss=(le / level_boot.std(ddof=1)) ** 2))
    cells = pl.DataFrame(rows)
    cells.write_csv(out / "independent_cells.csv")
    pl.DataFrame(betas).write_csv(out / "independent_beta.csv")
    by_seg = cells.group_by("model", "segment").agg(
        pl.col("loss", "level_loss").mean(), pl.col("error").mean().alias("bias"),
        pl.col("error").pow(2).mean().sqrt().alias("rmse"), pl.col("level_error").pow(2).mean().sqrt().alias("level_rmse"))
    summary = by_seg.group_by("model").agg(pl.exclude("segment").mean()).sort("loss")
    by_seg.sort("segment", "loss").write_csv(out / "independent_by_segment.csv")
    summary.write_csv(out / "independent_summary.csv")

    # production rule on supplied A/B curves
    ref = pl.read_parquet(ROOT / "data/markets_ab_reference_curves.parquet").sort("market", "segment", "horizon_days")
    rows = []
    for (mk, seg), g in ref.group_by(["market", "segment"], maintain_order=True):
        ex = g.filter(pl.col("value_type") == "extrapolated")
        if ex.height:
            ob = g.filter((pl.col("value_type") == "observed") & (pl.col("ftd_count") >= SUPPORT))
            hs = ob["horizon_days"].to_numpy()
            p = production_levels(hs, ob["vtd"].to_numpy(), ex["horizon_days"].to_numpy())
            for h, a, q in zip(ex["horizon_days"], ex["vtd"], p):
                rows.append(dict(market=mk, segment=seg, h=h, supplied=a, rebuilt=float(q), diff=float(q - a)))
    pl.DataFrame(rows).write_csv(out / "independent_ab.csv")
    ab = np.array([r["diff"] for r in rows])
    pl.Config.set_tbl_rows(100), pl.Config.set_tbl_cols(30), pl.Config.set_tbl_width_chars(200)
    print(pl.DataFrame(betas), summary, by_seg.sort("segment", "loss"))
    print(cells.filter(pl.col("model") == "flat").select("cutoff", "segment", "base", "h", "n", "truth", "se", "level_truth"))
    print("A/B cells", len(ab), "max |diff|", np.abs(ab).max())


if __name__ == "__main__":
    main()
