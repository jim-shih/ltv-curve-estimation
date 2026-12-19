"""Workstream 1: distribution, influence, stability, uncertainty, cohorts, monotonic bias.

Every public function returns a polars DataFrame. Nothing here forecasts.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl
from scipy.optimize import isotonic_regression

import common as k

MAIN = ["aurora", "borealis", "cobalt", "dune"]
LAG = 13  # days by which values trail days_observed; see lag_by_interval
NAMED = ["user_04812", "user_01782", "user_02377", "user_06403", "user_12686", "user_07420", "user_04719"]
ALPHAS = {"a1.1": 1.1, "a1.3": 1.3, "a1.6": 1.6, "a2.5": 2.5}


def _raw() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """days_observed, segment, and the unmasked value matrix with a D0 = 0 column."""
    df = pl.read_parquet(k.ROOT / "data/market_c_user_level.parquet")
    v = df.select([f"vtd_d{h}" for h in k.HORIZONS]).to_numpy()
    return df["days_observed"].to_numpy(), df["segment"].str.strip_prefix("segment_").to_numpy(), np.c_[np.zeros(len(v)), v]


# ---------- value lag ----------
def lag_by_day(max_day: int = 30) -> pl.DataFrame:
    """Share of users with zero value at every horizon, by exact days_observed."""
    o, _, v = _raw()
    z = (v == 0).all(1)
    return pl.DataFrame([(d, int((o == d).sum()), float(z[o == d].mean())) for d in range(max_day + 1) if (o == d).any()],
                        schema=["days_observed", "users", "share_all_zero"], orient="row")


def lag_by_interval() -> pl.DataFrame:
    """Earliest days_observed (relative to interval start) at which any value changes."""
    o, _, v = _raw()
    H, rows = [0] + k.HORIZONS, []
    for i, (a, b) in enumerate(zip(H, H[1:])):
        ch = v[:, i] != v[:, i + 1]
        early = (o > a) & (o < a + LAG)
        fresh, settled = (o >= b) & (o < b + LAG), (o >= b + LAG) & (o < b + 5 * LAG)
        rows.append((a, b, int((o[ch] - a).min()), int(early.sum()), int(ch[early].sum()), int(fresh.sum()),
                     float(ch[fresh].mean()) if fresh.any() else None, float(ch[settled].mean()) if settled.any() else None))
    return pl.DataFrame(rows, orient="row", schema=["start", "end", "min_days_past_start", "users_0_12_past_start",
                        "changed_0_12", "n_first_13_days_after_end", "change_rate_first_13", "change_rate_next_52"])


def lag_effect() -> pl.DataFrame:
    """Count and mean under the assignment's rule versus requiring LAG more days."""
    o, s, v = _raw()
    rows = []
    for seg in k.SEGMENTS:
        for i, h in enumerate(k.HORIZONS, 1):
            m0, m1 = (s == seg) & (o >= h), (s == seg) & (o >= h + LAG)
            if m0.any():
                rows.append((seg, h, int(m0.sum()), int(m1.sum()), float(v[m0, i].mean()), float(v[m1, i].mean()) if m1.any() else None))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n_rule", "n_settled", "mean_rule", "mean_settled"]).with_columns(
        share_unsettled=1 - pl.col("n_settled") / pl.col("n_rule"),
        loses_500=(pl.col("n_rule") >= k.THRESHOLD) & (pl.col("n_settled") < k.THRESHOLD))


# ---------- cells and influence ----------
def _k_to_move(x: np.ndarray, frac: float = 0.25) -> int:
    """Fewest users whose removal moves the mean by frac, taking one tail at a time."""
    n, m, best = len(x), x.mean(), len(x)
    for y in (np.sort(x), np.sort(x)[::-1]):
        j = np.arange(1, n)
        left = (x.sum() - np.cumsum(y)[:-1]) / (n - j)
        hit = np.flatnonzero(np.abs(left - m) >= frac * abs(m))
        best = min(best, int(hit[0]) + 1) if len(hit) else best
    return best


def cell_summary() -> pl.DataFrame:
    """Count eligibility and reliability per cell, under the assignment's maturity rule."""
    c, rows = k.load_c(), []
    for s in k.SEGMENTS:
        for h in k.HORIZONS:
            x = k.values(c, s, h)
            if len(x) < 5:
                continue
            m, i = x.mean(), np.abs(x - x.mean()).argmax()
            loo, d2 = np.delete(x, i).mean(), (x - m) ** 2
            rows.append((s, h, len(x), len(x) >= k.THRESHOLD, m, x.std(ddof=1) / len(x) ** .5, float(np.median(x)), loo,
                         bool(abs(loo - m) > .25 * abs(m) or loo * m < 0), _k_to_move(x), float(d2.max() / d2.sum())))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n", "count_eligible", "mean", "se", "median",
                        "mean_drop1", "fragile", "users_to_move_25pct", "top1_share_of_variance"])


def topk_curve(horizon: int = 60, kmax: int = 50) -> pl.DataFrame:
    """Mean after removing the k largest-|value| users."""
    c, out = k.load_c(), []
    for s in MAIN:
        x = k.values(c, s, horizon)
        x = x[np.argsort(-np.abs(x))]
        out += [(s, j, float(x[j:].mean())) for j in range(kmax + 1)]
    return pl.DataFrame(out, orient="row", schema=["segment", "k_removed", "mean"])


# ---------- shape ----------
def unit_bands(horizon: int = 30) -> pl.DataFrame:
    """Histogram of the body, showing bands at fixed multiples of one unit."""
    x = k.load_c()[f"vtd_d{horizon}"].drop_nulls().to_numpy()
    n, e = np.histogram(x, bins=np.arange(-5, 20.01, .1))
    return pl.DataFrame({"left": e[:-1], "share": n / len(x)})


def survival(horizon: int = 60) -> pl.DataFrame:
    """Empirical P(|V| > x) by sign, pooled over segments."""
    x = k.load_c()[f"vtd_d{horizon}"].drop_nulls().to_numpy()
    return pl.concat([pl.DataFrame({"sign": lab, "x": t, "p": np.arange(1, len(t) + 1) / len(x)})
                      for lab, t in (("gain", np.sort(x[x > 0])[::-1]), ("loss", np.sort(-x[x < 0])[::-1]))])


def tail_index() -> pl.DataFrame:
    """Hill index by sign and number of tail users, for levels and paired increments."""
    c, rows = k.load_c(), []
    series = {f"D{h}": c[f"vtd_d{h}"].drop_nulls().to_numpy() for h in (7, 30, 60, 120, 150)}
    for a, b in ((7, 30), (30, 60), (60, 120)):
        series[f"D{a}-D{b} change"] = c.select(pl.col(f"vtd_d{b}") - pl.col(f"vtd_d{a}")).to_series().drop_nulls().to_numpy()
    for name, x in series.items():
        for lab, t in (("gain", x[x > 0]), ("loss", -x[x < 0])):
            t = np.sort(t)[::-1]
            for q in (25, 50, 100, 200, 400):
                if q < len(t) / 2:
                    a = 1 / np.mean(np.log(t[:q] / t[q]))
                    rows.append((name, lab, q, float(t[q]), float(a), float(a - 1.96 * a / q ** .5), float(a + 1.96 * a / q ** .5)))
    return pl.DataFrame(rows, orient="row", schema=["series", "sign", "k", "threshold", "alpha", "lo", "hi"])


def gap_test() -> pl.DataFrame:
    """Are the largest values detached? Under a Pareto tail P(X_j/X_{j+1} > r) = r^(-j*alpha)."""
    c, rows = k.load_c(), []
    for h in (60, 90, 120, 150):
        x = c[f"vtd_d{h}"].drop_nulls().to_numpy()
        for lab, t in (("gain", x[x > 0]), ("loss", -x[x < 0])):
            t = np.sort(t)[::-1]
            a = 1 / np.mean(np.log(t[3:100] / t[100]))  # index excludes the 3 values under test
            for j in (1, 2, 3):
                r = t[j - 1] / t[j]
                rows.append((h, lab, j, float(t[j - 1]), float(r), float(a), float(r ** (-j * a))))
    return pl.DataFrame(rows, orient="row", schema=["horizon", "sign", "rank", "value", "ratio_to_next", "alpha", "p_value"])


def trajectories(n: int = 20) -> pl.DataFrame:
    """Largest users by peak |value|: is the total one jump or accumulated?"""
    c = k.load_c()
    cols = [f"vtd_d{h}" for h in k.HORIZONS]
    c = c.with_columns(peak=pl.max_horizontal(pl.col(cols).abs())).sort("peak", descending=True, nulls_last=True)
    top = c.filter(pl.col("user_id").is_in(c["user_id"][:n].to_list() + NAMED))
    rows = []
    for r in top.iter_rows(named=True):
        v = np.array([0.] + [r[x] for x in cols if r[x] is not None])
        d = np.diff(v)
        i = np.abs(d).argmax()
        rows.append((r["user_id"], r["segment"], r["days_observed"], float(v[-1]), r["peak"], f"D{([0] + k.HORIZONS)[i]}-D{k.HORIZONS[i]}",
                     float(d[i]), float(abs(d[i]) / np.abs(d).sum()), int((d != 0).sum()), int((np.diff(np.sign(d[d != 0])) != 0).sum())))
    return pl.DataFrame(rows, orient="row", schema=["user_id", "segment", "days_observed", "last_value", "peak_abs", "largest_jump_interval",
                        "largest_jump", "jump_share_of_movement", "intervals_moved", "direction_changes"])


# ---------- stability ----------
def subsample_stability(reps: int = 1000) -> pl.DataFrame:
    """Spread of the mean at sample size m, drawing users with replacement from the observed cell."""
    rng, c, rows = np.random.default_rng(k.SEED), k.load_c(), []
    for s in MAIN:
        for h in (30, 60, 120):
            x = k.values(c, s, h)
            for m in (100, 250, 500, 1000, 2000):
                b = x[rng.integers(len(x), size=(reps, m))].mean(1)
                lo, hi = np.quantile(b, [.1, .9])
                rows.append((s, h, len(x), m, float(x.mean()), float(lo), float(hi), float((b * x.mean() < 0).mean())))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n_cell", "m", "cell_mean", "p10", "p90", "share_wrong_sign"])


def split_half(reps: int = 1000) -> pl.DataFrame:
    """Median absolute gap between the means of two random halves."""
    rng, c, rows = np.random.default_rng(k.SEED), k.load_c(), []
    for s in MAIN:
        for h in (30, 60, 120, 150):
            x = k.values(c, s, h)
            g = []
            for _ in range(reps):
                p = rng.permutation(x)
                g.append(abs(p[: len(x) // 2].mean() - p[len(x) // 2:].mean()))
            rows.append((s, h, len(x), float(x.mean()), float(np.median(g)), float(np.median(g) / abs(x.mean()))))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n", "mean", "median_gap", "gap_over_mean"])


def required_n(target: float = 2.0) -> pl.DataFrame:
    """Users needed for SE = target, if the variance is finite or if the tail index is 1.3."""
    d = cell_summary().filter(pl.col("count_eligible") & pl.col("horizon").is_in([30, 60, 120, 150]))
    r = pl.col("se") / target
    return d.select("segment", "horizon", "n", "se", n_if_finite_variance=(pl.col("n") * r ** 2).round(), n_if_alpha_1_3=(pl.col("n") * r ** (1.3 / .3)).round())


# ---------- simulation ----------
def _population(name: str):
    """Observed D120 body with Pareto tails beyond the 98th percentile of |V|. Returns sampler and true mean."""
    c = k.load_c()
    x = np.concatenate([k.values(c, s, 120) for s in MAIN])
    if name == "observed":
        return (lambda rng, size: x[rng.integers(len(x), size=size)]), float(x.mean())
    u = np.quantile(np.abs(x), .98)
    body, pg, pl_ = x[np.abs(x) <= u], float((x > u).mean()), float((x < -u).mean())
    if name == "gain_only_a1.3":
        pg, pl_, a, cap = pg + pl_, 0., 1.3, np.inf
    elif name == "capped_a1.1":
        a, cap = 1.1, 50_000.
    else:
        a, cap = ALPHAS[name], np.inf
    et = u * a / (a - 1) if np.isinf(cap) else u + u ** a * (cap ** (1 - a) - u ** (1 - a)) / (1 - a)

    def draw(rng, size):
        w = rng.random(size)
        t = np.minimum(u * rng.random(size) ** (-1 / a), cap)
        return np.where(w < pg, t, np.where(w < pg + pl_, -t, body[rng.integers(len(body), size=size)]))

    return draw, float((1 - pg - pl_) * body.mean() + (pg - pl_) * et)


POPS = ["observed", "a1.1", "capped_a1.1", "a1.3", "gain_only_a1.3", "a1.6", "a2.5"]


def _cover(task):
    name, n, reps, B = task
    rng = np.random.default_rng([k.SEED, POPS.index(name), n])
    draw, mu = _population(name)
    m = int(n ** .75)
    hit, wid = {q: [] for q in ("normal", "percentile", "bootstrap_t", "m_out_of_n_t")}, {q: [] for q in ("normal", "percentile", "bootstrap_t", "m_out_of_n_t")}
    for _ in range(reps):
        x = draw(rng, n)
        xb, se = x.mean(), x.std(ddof=1) / n ** .5
        b = x[rng.integers(n, size=(B, n))]
        bm, bs = b.mean(1), b.std(1, ddof=1) / n ** .5
        c = x[rng.integers(n, size=(B, m))]
        tb, tm = (bm - xb) / bs, (c.mean(1) - xb) / (c.std(1, ddof=1) / m ** .5)
        qs = lambda t: (xb - np.quantile(t, .975) * se, xb - np.quantile(t, .025) * se)
        for q, (lo, hi) in {"normal": (xb - 1.96 * se, xb + 1.96 * se), "percentile": tuple(np.quantile(bm, [.025, .975])),
                            "bootstrap_t": qs(tb), "m_out_of_n_t": qs(tm)}.items():
            hit[q].append(lo <= mu <= hi)
            wid[q].append(hi - lo)
    return [(name, n, q, mu, float(np.mean(hit[q])), float(np.median(wid[q]))) for q in hit]


def coverage(reps: int = 500, B: int = 300, workers: int = 3) -> pl.DataFrame:
    """Actual coverage of nominal 95% intervals for the raw mean. Monte Carlo SE is at most 2.2 points at 500 reps."""
    with ProcessPoolExecutor(workers) as ex:
        out = list(ex.map(_cover, [(p, n, reps, B) for n in (2000, 600) for p in POPS]))
    return pl.DataFrame(sum(out, []), orient="row", schema=["population", "n", "method", "true_mean", "coverage", "median_width"]).sort("population", "n", "method")


def estimators(reps: int = 3000) -> pl.DataFrame:
    """Error of candidate estimators for the raw population mean."""
    rows = []
    for name in POPS:
        draw, mu = _population(name)
        for n in (600, 2000):
            rng = np.random.default_rng([k.SEED, 7, POPS.index(name), n])
            est = {q: [] for q in ("raw", "winsor_0.1pct", "winsor_0.5pct", "trim_0.5pct", "median_of_means_10", "winsor_0.5pct_plus_pooled_tail")}
            for _ in range(reps // 500):
                x = np.sort(draw(rng, (500, n)), 1)
                w = lambda f: np.clip(x, np.quantile(x, f, 1)[:, None], np.quantile(x, 1 - f, 1)[:, None]).mean(1)
                j = int(np.ceil(.005 * n))
                est["raw"].append(x.mean(1))
                est["winsor_0.1pct"].append(w(.001))
                est["winsor_0.5pct"].append(w(.005))
                est["trim_0.5pct"].append(x[:, j:-j].mean(1))
                y = rng.permuted(x, axis=1)
                est["median_of_means_10"].append(np.median(y.reshape(500, 10, -1).mean(2), 1))
                pool = draw(rng, (500, 6000))  # other segments, assumed to share the same tail
                lo, hi = np.quantile(pool, [.005, .995], 1)
                est["winsor_0.5pct_plus_pooled_tail"].append(w(.005) + (pool - np.clip(pool, lo[:, None], hi[:, None])).mean(1))
            for q, v in est.items():
                e = np.concatenate(v) - mu
                rows.append((name, n, q, mu, float(e.mean()), float(e.std()), float((e ** 2).mean() ** .5), float(np.median(np.abs(e)))))
    return pl.DataFrame(rows, orient="row", schema=["population", "n", "estimator", "true_mean", "bias", "sd", "rmse", "median_abs_error"])


# ---------- cohorts ----------
def cohort_tests(perms: int = 1999) -> pl.DataFrame:
    """H3 at early horizons, settled users only. Trend tests use rank or value against days_observed."""
    rng = np.random.default_rng(k.SEED)
    o, s, v = _raw()
    rows = []
    for seg in MAIN + ["ember", "fjord"]:
        for h in (7, 14, 30):
            m = (s == seg) & (o >= h + LAG + 1)
            d, x = o[m].astype(float), v[m, k.HORIZONS.index(h) + 1]
            bulk = np.clip(x, *np.quantile(x, [.1, .9]))
            rank = np.argsort(np.argsort(x)).astype(float)
            dr, old = np.argsort(np.argsort(d)).astype(float), d >= np.median(d)
            P = np.stack([rng.permutation(len(x)) for _ in range(perms)])
            for test, y, g in (("rank trend", rank, dr), ("bulk-mean trend", bulk, d), ("raw-mean trend", x, d), ("bulk-mean split", bulk, old.astype(float)), ("raw-mean split", x, old.astype(float))):
                gc = g - g.mean()
                t0, t = y @ gc, y[P] @ gc
                p = (1 + (np.abs(t) >= abs(t0) - 1e-9).sum()) / (perms + 1)
                rows.append((seg, h, len(x), test, float(np.corrcoef(y, g)[0, 1]), float(y[old].mean()), float(y[~old].mean()), float(p)))
    df = pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n", "test", "correlation", "older_half", "newer_half", "p"])
    out = []
    for _, g in df.group_by("test", maintain_order=True):  # Holm within each test family
        p = g["p"].to_numpy()
        i = np.argsort(p)
        adj = np.empty(len(p))
        adj[i] = np.minimum(np.maximum.accumulate(p[i] * (len(p) - np.arange(len(p)))), 1)
        out.append(g.with_columns(p_holm=pl.Series(adj)))
    return pl.concat(out)


def cohort_bins(horizon: int = 7) -> pl.DataFrame:
    """Gradual drift: bulk statistics by cohort age, settled users only."""
    o, s, v = _raw()
    x, edges, rows = v[:, k.HORIZONS.index(horizon) + 1], [20, 35, 50, 70, 90, 120, 150, 180, 800], []
    for seg in MAIN:
        for a, b in zip(edges, edges[1:]):
            m = (s == seg) & (o >= max(a, horizon + LAG + 1)) & (o < b)
            if m.sum() >= 30:
                y = x[m]
                rows.append((seg, a, b, int(m.sum()), float(np.median(y)), float(np.clip(y, *np.quantile(x[s == seg], [.1, .9])).mean()), float((y < 1.1).mean()), float(y.mean())))
    return pl.DataFrame(rows, orient="row", schema=["segment", "age_from", "age_to", "n", "median", "clipped_mean", "share_below_1.1", "raw_mean"])


# ---------- monotonicity ----------
def monotonic_bias(reps: int = 1000) -> pl.DataFrame:
    """Bias added by cumulative-maximum and isotonic smoothing, using resampled real users as noise."""
    rng, c, rows = np.random.default_rng(k.SEED), k.load_c(), []
    for s in MAIN:
        d = c.filter(pl.col("segment") == s)
        hs = [h for h in k.HORIZONS if len(k.values(c, s, h)) >= k.THRESHOLD]
        V = d.select([f"vtd_d{h}" for h in hs]).to_numpy()
        M = ~np.isnan(V)
        W = rng.poisson(1, size=(reps, len(V))).astype(float)
        noise = (W @ np.where(M, V, 0)) / (W @ M) - np.nanmean(V, 0)
        hh, n = np.array(hs, float), M.sum(0)
        for truth, mu in (("flat", np.full(len(hs), 10.)), ("rising 0.1/day", 10 + .1 * hh), ("falling 0.05/day", 10 - .05 * hh)):
            y = mu + noise
            iso = np.stack([isotonic_regression(r, weights=n).x for r in y])
            for meth, z in (("unsmoothed", y), ("cumulative max", np.maximum.accumulate(y, 1)), ("isotonic", iso)):
                e = z - mu
                rows.append((s, truth, meth, hs[-1], float(e.mean()), float(e[:, -1].mean()), float((e[:, -1] ** 2).mean() ** .5)))
    return pl.DataFrame(rows, orient="row", schema=["segment", "truth", "method", "last_horizon", "bias_all_horizons", "bias_last_horizon", "rmse_last_horizon"])


def increment_tests(reps: int = 2000) -> pl.DataFrame:
    """H2: paired mean change between horizons with a bootstrap interval; settled users only."""
    rng = np.random.default_rng(k.SEED)
    o, s, v = _raw()
    rows = []
    for seg in MAIN:
        for a, b in ((7, 30), (30, 60), (60, 90), (90, 120), (120, 150)):
            m = (s == seg) & (o >= b + LAG + 1)
            if m.sum() < k.THRESHOLD:
                continue
            x = v[m, k.HORIZONS.index(b) + 1] - v[m, k.HORIZONS.index(a) + 1]
            bs = np.concatenate([x[rng.integers(len(x), size=(500, len(x)))].mean(1) for _ in range(reps // 500)])
            i = np.abs(x - x.mean()).argmax()
            rows.append((seg, a, b, len(x), float(x.mean()), *map(float, np.quantile(bs, [.025, .975])), float(np.delete(x, i).mean()), float((x > 0).mean()), float((x < 0).mean())))
    return pl.DataFrame(rows, orient="row", schema=["segment", "from", "to", "n", "mean_change", "lo95", "hi95", "mean_change_drop1", "share_up", "share_down"])


if __name__ == "__main__":
    import time
    pl.Config(tbl_rows=200, tbl_cols=20, tbl_width_chars=200, float_precision=3, tbl_formatting="ASCII_MARKDOWN", tbl_hide_column_data_types=True, tbl_hide_dataframe_shape=True)
    for f in (lag_by_day, lag_by_interval, lag_effect, cell_summary, tail_index, gap_test, trajectories, subsample_stability, split_half,
              required_n, coverage, estimators, cohort_tests, cohort_bins, monotonic_bias, increment_tests):
        t = time.time()
        r = f()
        print(f"\n## {f.__name__} ({time.time() - t:.1f}s)\n{r}")
