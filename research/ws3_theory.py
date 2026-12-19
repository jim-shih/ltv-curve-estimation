"""Workstream 3: synthetic and analytic checks of the methods under consideration.

All simulated parameters are illustrative. None is fitted to Market C. Only
drift_precision() and cell_influence() read Market C, to see whether the protocol's tests have power.
"""
import numpy as np
import polars as pl
from scipy import stats

from common import HORIZONS, SEED, THRESHOLD, load_c, load_ref, values

H = np.array(HORIZONS, float)


def growth_shapes() -> dict:
    """Mean cumulative value G(n) implied by S(n) * m(n) = G'(n); every shape has G(360) = 100."""
    f = {
        "linear: constant S*m": lambda n: n,
        "saturating: exponential decay, 60d": lambda n: 1 - np.exp(-n / 60),
        "saturating: exponential decay, 180d": lambda n: 1 - np.exp(-n / 180),
        "power 0.5: retention ~ n^-0.5": lambda n: n**0.5,
        "power 0.8: retention ~ n^-0.2": lambda n: n**0.8,
        "logarithmic: retention ~ 1/n": lambda n: np.log1p(n / 7),
        "convex 1.3: value per active grows": lambda n: n**1.3,
    }
    return {k: (lambda n, g=g: 100 * g(np.asarray(n, float)) / g(360.0)) for k, g in f.items()}


def ols_weights(last: int, target: int = 360) -> pl.DataFrame:
    """Weight each fitted horizon gets in the production OLS prediction at `target`."""
    x = H[H <= last]
    d = x - x.mean()
    w = 1 / len(x) + (target - x.mean()) * d / (d @ d)
    return pl.DataFrame({"horizon": x.astype(int), "weight": w})


def extrapolation_bias() -> pl.DataFrame:
    """Noise-free D360 error (truth = 100) of OLS and of holding the last value flat."""
    rows = []
    for name, g in growth_shapes().items():
        for last in (60, 150, 210):
            x = H[H <= last]
            p = max(np.polyval(np.polyfit(x, g(x), 1), 360), g(last), 0)
            rows.append((name, last, float(p - 100), float(g(last) - 100)))
    return pl.DataFrame(rows, orient="row", schema=["shape", "last_fitted", "ols_error", "flat_error"])


def monotone_bias(sims: int = 20000, n0: int = 3000, decay: float = 0.012) -> pl.DataFrame:
    """Flat or falling truth, staggered maturity: bias of raw, isotonic and running-max means.

    Unit = standard error of the raw mean at the last supported horizon (D150).
    Cumulative values are random walks, so horizon means are correlated; each
    horizon keeps only the mature share n0 * exp(-decay * h).
    """
    rng = np.random.default_rng(SEED)
    x = H[H <= 150]
    n = (n0 * np.exp(-decay * x)).astype(int)
    k = len(x)
    cells = n - np.r_[n[1:], 0]
    total = np.zeros((sims, k))
    step = np.sqrt(np.diff(np.r_[0, x]))
    for j in range(k):  # cohorts whose last mature horizon is j; their sums are exact Gaussian walks
        total[:, : j + 1] += np.cumsum(rng.normal(size=(sims, j + 1)) * step[: j + 1], 1) * np.sqrt(cells[j])
    noise = total / n
    noise /= noise[:, -1].std()
    rows = []
    for label, slope in (("flat", 0.0), ("falls 1 SE by D150", -1.0), ("rises 1 SE by D150", 1.0)):
        truth = slope * (x - x[0]) / (x[-1] - x[0])
        y = truth + noise
        rmax = np.maximum.accumulate(y, 1)
        iso = np.array([_pava(r, n) for r in y[:4000]])
        for m, z in (("raw", y), ("isotonic", iso), ("running max", rmax)):
            xc = x - x.mean()
            pred = z.mean(1) + (z @ xc) / (xc @ xc) * (360 - x.mean())
            t360 = slope * (360 - x[0]) / (x[-1] - x[0])
            rows.append((label, m, float((z[:, 0] - truth[0]).mean()), float((z[:, -1] - truth[-1]).mean()),
                         float(pred.mean() - t360)))
    return pl.DataFrame(rows, orient="row", schema=["truth", "constraint", "bias_D7", "bias_D150", "bias_ols_D360"])


def _pava(y, w):
    out = []
    for v, q in zip(y, w):
        out.append([v, q, 1])
        while len(out) > 1 and out[-2][0] > out[-1][0]:
            b = out.pop()
            a = out[-1]
            s = a[1] + b[1]
            out[-1] = [(a[0] * a[1] + b[0] * b[1]) / s, s, a[2] + b[2]]
    return np.concatenate([[v] * c for v, _, c in out])


def cohort_estimators(sims: int = 300, n_users: int = 4000) -> pl.DataFrame:
    """D150 bias and SD of the mature mean, paired-increment sum and IPW under cohort drift.

    True all-user D150 mean is 20 (5 by D7, then equal 5-unit steps to D30, D90, D150).
    Drift makes the oldest cohort 1.5x and the newest 0.5x on the stated component.
    """
    rng = np.random.default_rng(SEED + 1)
    hs = np.array([7, 30, 90, 150])
    rows = []
    for drift in ("none", "early level only", "later growth only", "both"):
        est = {"mature mean": [], "paired increments": [], "IPW": []}
        for _ in range(sims):
            age = rng.uniform(7, 220, n_users)
            f = 0.5 + (age - 7) / 213
            mult = np.ones((n_users, 4))
            if drift in ("early level only", "both"):
                mult[:, 0] = f
            if drift in ("later growth only", "both"):
                mult[:, 1:] = f[:, None]
            inc = 5 * mult + rng.normal(0, 25, (n_users, 4))
            v = inc.cumsum(1)
            ok = age[:, None] >= hs
            est["mature mean"].append(v[ok[:, 3], 3].mean())
            est["paired increments"].append(sum(inc[ok[:, j], j].mean() for j in range(4)))
            est["IPW"].append((v[:, 3] * ok[:, 3] / ok[:, 3].mean()).mean())
        for m, e in est.items():
            rows.append((drift, m, float(np.mean(e) - 20), float(np.std(e))))
    return pl.DataFrame(rows, orient="row", schema=["drift", "estimator", "bias", "sd"])


def _tail_sample(rng, shape, alpha, p_up, p_down, xm=50.0):
    """Bulk normal(5, 5) plus rare Pareto gains and losses."""
    u = rng.random(shape)
    par = xm * (1 - rng.random(shape)) ** (-1 / alpha)
    return np.where(u < p_up, par, np.where(u < p_up + p_down, -par, rng.normal(5, 5, shape)))


def _catoni(x, n):
    a = np.sqrt(2 * np.log(40) / (n * x.var(1)))[:, None]
    t = np.median(x, 1)[:, None]
    for _ in range(60):
        z = a * (x - t)
        t = t + (np.sign(z) * np.log1p(np.abs(z) + z * z / 2)).mean(1, keepdims=True) / a
    return t[:, 0]


def _pareto_splice(x, frac):
    """Empirical body plus a Hill-fitted Pareto mean in each tail (tail index floored at 1.1)."""
    n = x.shape[1]
    k = max(3, int(frac * n))
    s = np.sort(x, 1)
    out = s[:, k:-k].sum(1) / n
    for sign, tail in ((1, s[:, -k:]), (-1, -s[:, :k][:, ::-1])):
        u = np.maximum(tail[:, :1], 1e-9)
        a = np.maximum(1 / np.maximum(np.log(np.maximum(tail, u) / u).mean(1), 1e-9), 1.1)
        out += sign * k / n * u[:, 0] * a / (a - 1)
    return out


def mean_estimators(sims: int = 1500) -> pl.DataFrame:
    """Error for the raw mean of seven estimators under symmetric and skewed Pareto tails.

    The splice thresholds sit inside (0.4%) and partly below (1%) the true tail.
    """
    rng = np.random.default_rng(SEED + 2)
    rows = []
    for alpha in (1.5, 2.5):
        for label, pu, pd_ in (("symmetric", 0.01, 0.01), ("skewed to gains", 0.015, 0.005)):
            mu = 5 * (1 - pu - pd_) + (pu - pd_) * 50 * alpha / (alpha - 1)
            for n in (500, 3000):
                x = _tail_sample(rng, (sims, n), alpha, pu, pd_)
                lo, hi = np.quantile(x, [0.005, 0.995], axis=1)
                s = np.sort(x, 1)
                k = int(0.005 * n)
                ests = {
                    "raw mean": x.mean(1),
                    "winsor 0.5%": np.clip(x, lo[:, None], hi[:, None]).mean(1),
                    "trim 0.5%": s[:, k:-k].mean(1),
                    "median of 20 means": np.median(x[:, : n // 20 * 20].reshape(sims, 20, -1).mean(2), 1),
                    "Catoni": _catoni(x, n),
                    "Pareto splice, top 0.4%": _pareto_splice(x, 0.004),
                    "Pareto splice, top 1%": _pareto_splice(x, 0.01),
                }
                for m, e in ests.items():
                    rows.append((alpha, label, n, round(mu, 2), m, float(np.median(e) - mu),
                                 float(np.median(np.abs(e - mu))), float(np.quantile(np.abs(e - mu), 0.95))))
    return pl.DataFrame(rows, orient="row",
                        schema=["alpha", "tails", "n", "true_mean", "estimator", "median_bias", "median_abs_err", "p95_abs_err"])


def bootstrap_coverage(sims: int = 400, boots: int = 400) -> pl.DataFrame:
    """Coverage of nominal 80% and 95% percentile-bootstrap intervals for the mean."""
    rng = np.random.default_rng(SEED + 3)
    rows = []
    for alpha in (1.2, 1.5, 2.5):
        for n in (500, 2000):
            mu = 5 * 0.98 + 0.01 * 50 * alpha / (alpha - 1)
            hit = np.zeros(2)
            for _ in range(sims):
                x = _tail_sample(rng, n, alpha, 0.015, 0.005)
                b = x[rng.integers(0, n, (boots, n), dtype=np.int32)].mean(1)
                for j, c in enumerate((0.8, 0.95)):
                    lo, hi = np.quantile(b, [(1 - c) / 2, (1 + c) / 2])
                    hit[j] += lo <= mu <= hi
            rows.append((alpha, n, *(hit / sims)))
    return pl.DataFrame(rows, orient="row", schema=["alpha", "n", "cover_80", "cover_95"])


def variance_share(sims: int = 2000) -> pl.DataFrame:
    """Largest single-user share of the sum of squares, R^2 = z_max^2 / n. It also equals
    (leave-one-out shift in standard errors)^2, and tends to 0 only if variance is finite."""
    rng = np.random.default_rng(SEED + 4)
    rows = []
    for label, draw in (("normal", lambda s: rng.normal(size=s)),
                        ("Student t, tail 2.5", lambda s: rng.standard_t(2.5, s)),
                        ("Student t, tail 1.5", lambda s: rng.standard_t(1.5, s))):
        for n in (500, 5000):
            x = draw((sims, n))
            d2 = (x - x.mean(1, keepdims=True)) ** 2
            r = d2.max(1) / d2.sum(1)
            rows.append((label, n, float(np.median(r)), float(np.quantile(r, 0.9)), float((r > 0.25).mean())))
    return pl.DataFrame(rows, orient="row", schema=["distribution", "n", "median_share", "p90_share", "P(share>25%)"])


def adoption_rule(sims: int = 200000) -> pl.DataFrame:
    """P(challenger wins at least 3 of 4 segments) by true quality and truth noise.

    Segment errors are N(0, sd): incumbent sd 1, challenger sd as given. Both are scored
    against the same noisy truth (sd = noise). rho is the correlation of the two methods' errors.
    """
    rng = np.random.default_rng(SEED + 5)
    rows = []
    for ratio, label in ((0.5, "challenger half the error"), (1.0, "equal"), (1.5, "challenger 1.5x the error")):
        for noise in (0.0, 1.0, 2.0):
            e = rng.normal(size=(3, sims, 4))
            rho = 0.5
            inc = e[0]
            ch = ratio * (rho * e[0] + np.sqrt(1 - rho**2) * e[1])
            t = noise * e[2]
            wins = (np.abs(ch - t) < np.abs(inc - t)).sum(1)
            d = (ch - t) ** 2 - (inc - t) ** 2
            rows.append((label, noise, float((wins >= 3).mean()), float((wins == 4).mean()), float((d.sum(1) < 0).mean())))
    return pl.DataFrame(rows, orient="row",
                        schema=["true_quality", "truth_noise_sd", "P(3 of 4)", "P(4 of 4)", "P(lower total sq err)"])


def equivalence_power(band: float = 0.25) -> pl.DataFrame:
    """P(90% interval lies inside +/-band on the log scale) when true drift is exactly zero."""
    d = np.log(1 + band)
    se = np.array([0.05, 0.075, 0.10, 0.125, 0.15, 0.20, 0.30])
    p = np.maximum(2 * stats.norm.cdf(d / se - stats.norm.ppf(0.95)) - 1, 0)
    return pl.DataFrame({"se_log_drift": se, "power": p})


def two_market_uncertainty() -> pl.DataFrame:
    """What supported A/B D180/D30 growth ratios say about a third market's growth.

    Assumes markets are exchangeable draws on the log scale. `factor_80` is the 80%
    prediction interval for a new market, as a multiplicative factor each way.
    """
    g = (load_ref().filter(pl.col("supported") & pl.col("horizon_days").is_in([30, 180]))
         .pivot(on="horizon_days", index=["market", "segment"], values="vtd").drop_nulls()
         .with_columns(lg=(pl.col("180") / pl.col("30")).log())
         .pivot(on="market", index="segment", values="lg").drop_nulls().sort("segment"))
    a, b = g["A"].to_numpy(), g["B"].to_numpy()
    s = np.abs(a - b) / np.sqrt(2)
    pooled = np.sqrt((s**2).mean())
    rows = [(seg, float(np.exp(x)), float(np.exp(y)), float(q), 1, float(np.exp(stats.t.ppf(0.9, 1) * q * np.sqrt(1.5))))
            for seg, x, y, q in zip(g["segment"], a, b, s)]
    rows.append(("pooled over segments", None, None, float(pooled), len(s),
                 float(np.exp(stats.t.ppf(0.9, len(s)) * pooled * np.sqrt(1.5)))))
    return pl.DataFrame(rows, orient="row", schema=["segment", "A_growth", "B_growth", "sd_log", "df", "factor_80"])


def drift_precision(boots: int = 4000) -> pl.DataFrame:
    """Bootstrap SD of log(mean at last supported horizon / mean at D30), same users at both."""
    c, rng, rows = load_c(), np.random.default_rng(SEED + 6), []
    for seg, last in (("aurora", 180), ("borealis", 150), ("cobalt", 150), ("dune", 210)):
        d = c.filter((pl.col("segment") == seg) & (pl.col("days_observed") >= last))
        a, b = d["vtd_d30"].to_numpy(), d[f"vtd_d{last}"].to_numpy()
        i = rng.integers(0, len(a), (boots, len(a)))
        ma, mb = a[i].mean(1), b[i].mean(1)
        ok = (ma > 0) & (mb > 0)
        rows.append((seg, last, len(a), float(a.mean()), float(b.mean()), float(ok.mean()), float(np.log(mb[ok] / ma[ok]).std())))
    return pl.DataFrame(rows, orient="row", schema=["segment", "last", "n", "mean_D30", "mean_last", "share_log_defined", "sd_log_drift"])


def cell_influence() -> pl.DataFrame:
    """Count-eligible Market C cells: mean/SE, one-user variance share, and the 25% gate result."""
    c, rows = load_c(), []
    for seg in ("aurora", "borealis", "cobalt", "dune"):
        for h in HORIZONS:
            v = values(c, seg, h)
            if len(v) < THRESHOLD:
                continue
            m, d2 = v.mean(), (v - v.mean()) ** 2
            loo = np.delete(v, d2.argmax()).mean()
            rows.append((seg, h, len(v), float(m), float(m / (v.std(ddof=1) / len(v) ** 0.5)), float(d2.max() / d2.sum()),
                         bool(abs(loo - m) > 0.25 * abs(m) or loo * m < 0)))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n", "mean", "mean_over_se", "one_user_share", "fails_25pct_gate"])


TABLES = {
    "OLS weights for D360 when fitted to D150": lambda: ols_weights(150),
    "Extrapolation error at D360 (truth 100)": extrapolation_bias,
    "Monotone constraint bias, in SE at D150": monotone_bias,
    "Cohort drift: D150 bias (truth 20)": cohort_estimators,
    "Mean estimators under heavy tails": mean_estimators,
    "Bootstrap coverage": bootstrap_coverage,
    "One-user share of variance": variance_share,
    "Adoption rule": adoption_rule,
    "Equivalence band power at zero drift": equivalence_power,
    "Third-market uncertainty from two markets": two_market_uncertainty,
    "Market C: precision of the shape-drift test": drift_precision,
    "Market C: one-user variance share by cell": cell_influence,
}

if __name__ == "__main__":
    pl.Config(tbl_rows=100, tbl_cols=20, tbl_width_chars=200, float_precision=3, tbl_hide_dataframe_shape=True,
              tbl_hide_column_data_types=True, fmt_str_lengths=60)
    for title, f in TABLES.items():
        print(f"\n## {title}\n{f()}")
