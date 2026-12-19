"""Workstream 2: how value builds up in Market C, and what transfers from A/B.

Activity proxy: VTD differs between two horizons. Activity netting to zero is missed.
"Strict" maturity means days_observed >= horizon + LAG; see lag_evidence().
"""
import numpy as np
import polars as pl
from scipy import stats

from common import HORIZONS, ROOT, SEED, SEGMENTS, THRESHOLD, load_c, load_ref

LAG = 13
INTERVALS = list(zip(HORIZONS, HORIZONS[1:]))
MAIN = ["aurora", "borealis", "cobalt", "dune"]
PAIRS = ["aurora", "dune", "ember", "iris"]


def _raw():
    """Unmasked extract. Used only to study what the columns contain."""
    return pl.read_parquet(ROOT / "data/market_c_user_level.parquet").with_columns(
        pl.col("segment").str.strip_prefix("segment_")
    )


def _strict(seg, horizon, extra_cols=HORIZONS):
    d = load_c().filter(pl.col("days_observed") >= horizon + LAG)
    if seg != "all":
        d = d.filter(pl.col("segment") == seg)
    return d.select([f"vtd_d{h}" for h in extra_cols if h <= horizon]).to_numpy()


def _wilson(k, n):
    ci = stats.binomtest(int(k), int(n)).proportion_ci(method="wilson")
    return ci.low, ci.high


def _boot(n, b, rng):
    for _ in range(b):
        yield rng.integers(0, n, n)


# --- 1. What the columns contain -------------------------------------------------

def lag_evidence():
    """Per interval a->b: changes among users 0-12 vs 13-25 days past a, and the first offset with a change."""
    d, rows = _raw(), []
    for a, b in INTERVALS[:11]:
        x = d.select(off=pl.col("days_observed") - a, ch=pl.col(f"vtd_d{a}") != pl.col(f"vtd_d{b}"))
        early = x.filter(pl.col("off").is_between(0, LAG - 1))
        later = x.filter(pl.col("off").is_between(LAG, 2 * LAG - 1))
        rows.append((a, b, len(early), early["ch"].sum(), len(later), later["ch"].sum(),
                     x.filter(pl.col("ch"))["off"].min()))
    return pl.DataFrame(rows, orient="row", schema=["from", "to", "n_0_12", "changed_0_12", "n_13_25", "changed_13_25", "first_change_offset"])


def lag_d7_zero():
    """Share of users with D7 value exactly zero, by days_observed (independent check on the lag)."""
    return (_raw().filter(pl.col("days_observed") <= 25).group_by("days_observed")
            .agg(users=pl.len(), zero_share=(pl.col("vtd_d7") == 0).mean()).sort("days_observed"))


def maturity_impact():
    """Per cell: users and raw mean under the brief's rule and under strict maturity."""
    c, rows = load_c(), []
    for s in SEGMENTS:
        d = c.filter(pl.col("segment") == s)
        for h in HORIZONS:
            e = d.filter(pl.col("days_observed") >= h)
            if not len(e):
                continue
            t = e.filter(pl.col("days_observed") >= h + LAG)
            rows.append((s, h, len(e), len(t), 1 - len(t) / len(e), e[f"vtd_d{h}"].mean(), t[f"vtd_d{h}"].mean(),
                         len(e) >= THRESHOLD, len(t) >= THRESHOLD))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "n_rule", "n_strict", "truncated_share", "mean_rule", "mean_strict", "eligible_rule", "eligible_strict"])


def unit_structure(min_users=60):
    """Per days_observed: best unit u in [0.85, 1.05] and share of nonzero D7 values on u x a round grid.

    placebo_share applies the unit found 30 days away. The unit is chosen on half the users and scored on the other half.
    """
    grid = np.array([1, 2, 2.5, 5, 10, 15, 20, 25, 50, 100, 200, 250, 500, 1000])
    d = _raw().filter((pl.col("days_observed") >= 20) & (pl.col("vtd_d7") != 0))
    hit = lambda v, u: (np.abs(v[:, None] / u / grid - 1).min(1) < 1e-4).mean()
    days, rng = {}, np.random.default_rng(SEED)
    for (o,), g in d.group_by("days_observed"):
        if len(g) >= min_users:
            v = rng.permutation(g["vtd_d7"].to_numpy())
            days[o] = (v[::2], v[1::2])
    units = {}
    for o, (fit, _) in days.items():
        cand = np.unique(np.concatenate([fit / m for m in (1, 2.5, 5)]))
        cand = cand[(cand > 0.85) & (cand < 1.05)]
        units[o] = cand[int(np.argmax([hit(fit, u) for u in cand]))]
    rows = []
    for o in sorted(days):
        far = min(days, key=lambda x: abs(abs(x - o) - 30))
        v = days[o][1]
        rows.append((o, len(v), units[o], hit(v, units[o]), hit(v, units[far]), hit(v[v < 0], units[o]) if (v < 0).any() else None,
                     hit(-v[v < 0], units[o]) if (v < 0).any() else None))
    return pl.DataFrame(rows, orient="row", schema=["days_observed", "n_scored", "unit", "on_grid", "placebo_share", "neg_on_grid", "neg_abs_on_grid"]).drop("neg_on_grid")


# --- 2. Activity decomposition ----------------------------------------------------

def activity(strict=True):
    """Per segment x interval, users mature at the end: mean increment = p_active x change_if_active, and gain/loss parts.

    Interval lengths differ, so p_active is comparable only across equal windows: see equal_windows().
    """
    c, rows = load_c(), []
    for s in SEGMENTS + ["all"]:
        for a, b in INTERVALS:
            d = c.filter(pl.col("days_observed") >= b + (LAG if strict else 0))
            if s != "all":
                d = d.filter(pl.col("segment") == s)
            if len(d) < 30:
                continue
            x = (d[f"vtd_d{b}"] - d[f"vtd_d{a}"]).to_numpy()
            n, act = len(x), x != 0
            p, (lo, hi) = act.mean(), _wilson(act.sum(), n)
            g, l = x[x > 0], x[x < 0]
            rows.append((s, a, b, n, p, lo, hi, x[act].mean() if act.any() else None,
                         x.mean(), x.std(ddof=1) / n**0.5, len(g) / n, g.mean() if len(g) else None,
                         len(l) / n, l.mean() if len(l) else None, np.median(x[act]) if act.any() else None))
    return pl.DataFrame(rows, orient="row", schema=["segment", "from", "to", "n", "p_active", "p_lo", "p_hi", "change_if_active",
                        "mean_increment", "se", "p_gain", "mean_gain", "p_loss", "mean_loss", "median_change_if_active"])


def fixed_cohort(end=150):
    """Same users throughout: active share per interval, and share whose last change falls after each horizon."""
    rows = []
    hs = [h for h in HORIZONS if h <= end]
    for s in MAIN + ["all"]:
        v = _strict(s, end)
        if len(v) < 100:
            continue
        ch = np.diff(v, axis=1) != 0
        for j, (a, b) in enumerate(zip(hs, hs[1:])):
            k = ch[:, j].sum()
            rows.append((s, len(v), a, b, ch[:, j].mean(), *_wilson(k, len(v)), ch[:, j:].any(1).mean()))
    return pl.DataFrame(rows, orient="row", schema=["segment", "n", "from", "to", "p_active", "p_lo", "p_hi", "any_change_after_from"])


def equal_windows(end=150):
    """Same users, consecutive 30-day windows from D30: active share and mean size of change if active (signed and absolute)."""
    rows, hs = [], [h for h in range(30, end + 1, 30)]
    for s in MAIN + ["all"]:
        d = np.diff(_strict(s, end, hs), axis=1)
        if len(d) < 100:
            continue
        for j, a in enumerate(hs[:-1]):
            x = d[:, j]
            act = x != 0
            rows.append((s, len(x), a, a + 30, act.mean(), *_wilson(act.sum(), len(x)), x[act].mean(), np.median(np.abs(x[act])), x.mean(), x.std(ddof=1) / len(x) ** 0.5))
    return pl.DataFrame(rows, orient="row", schema=["segment", "n", "from", "to", "p_active", "p_lo", "p_hi", "change_if_active", "median_abs_change", "mean_increment", "se"])


def transitions():
    """Equal 30-day intervals D60-90-120-150, users strictly mature at D150.

    p_if_10 vs p_if_01: next-interval activity for users active once, earlier vs more recently.
    Stable user differences alone (Rasch form) imply the two are equal; recency dependence raises p_if_01.
    """
    rows = []
    for s in MAIN + ["all"]:
        c = np.diff(_strict(s, 150, [60, 90, 120, 150]), axis=1) != 0
        row = [s, len(c)]
        for m in ((c[:, 1]), (~c[:, 1]), (c[:, 0] & c[:, 1]), (c[:, 0] & ~c[:, 1]), (~c[:, 0] & c[:, 1]), (~c[:, 0] & ~c[:, 1])):
            row += [int(m.sum()), c[m, 2].mean() if m.any() else None]
        a, b = c[:, 0] & ~c[:, 1], ~c[:, 0] & c[:, 1]
        row.append(stats.fisher_exact([[c[a, 2].sum(), (~c[a, 2]).sum()], [c[b, 2].sum(), (~c[b, 2]).sum()]]).pvalue)
        rows.append(row)
    cols = ["segment", "n"]
    for k in ("active_prev", "idle_prev", "11", "10", "01", "00"):
        cols += [f"n_if_{k}", f"p_if_{k}"]
    return pl.DataFrame(rows, orient="row", schema=cols + ["p_value_10_vs_01"])


def cohort_activity():
    """Older vs newer users compared at the same early age, all strictly mature at D60. Fisher tests on activity."""
    c, rows = load_c(), []
    for s, cut in (("aurora", 163), ("borealis", 120), ("cobalt", 163), ("dune", 280)):
        d = c.filter((pl.col("segment") == s) & (pl.col("days_observed") >= 60 + LAG))
        old, new = d.filter(pl.col("days_observed") >= cut), d.filter(pl.col("days_observed") < cut)
        for a, b in ((7, 30), (30, 60)):
            k = [(x[f"vtd_d{a}"] != x[f"vtd_d{b}"]).sum() for x in (old, new)]
            t = stats.fisher_exact([[k[0], len(old) - k[0]], [k[1], len(new) - k[1]]])
            rows.append((s, cut, a, b, len(old), k[0] / len(old), len(new), k[1] / len(new), t.pvalue))
    return pl.DataFrame(rows, orient="row", schema=["segment", "old_from_day", "from", "to", "n_old", "p_old", "n_new", "p_new", "p_value"])


def d7_median_by_age():
    """Median D7 value for users observed 90+ days vs fewer, under the brief's rule and strict maturity."""
    c, rows = load_c(), []
    for s in MAIN:
        for rule, m in (("days_observed >= 7", 7), ("strict", 7 + LAG)):
            d = c.filter((pl.col("segment") == s) & (pl.col("days_observed") >= m))
            o, y = (d.filter(f)["vtd_d7"].to_numpy() for f in (pl.col("days_observed") >= 90, pl.col("days_observed") < 90))
            rows.append((s, rule, len(o), np.median(o), len(y), np.median(y), stats.mannwhitneyu(o, y).pvalue))
    return pl.DataFrame(rows, orient="row", schema=["segment", "rule", "n_old", "median_old", "n_new", "median_new", "p_value"])


def concentration(start=30, end=120):
    """How concentrated later change is: share of absolute later change from the top 1% of all users, and of users that change at all."""
    rows = []
    for s in MAIN + ["all"]:
        v = _strict(s, end)
        hs = [h for h in HORIZONS if h <= end]
        x = v[:, -1] - v[:, hs.index(start)]
        moved = (np.diff(v[:, hs.index(start):], axis=1) != 0).any(1)
        a = np.sort(np.abs(x))[::-1]
        k = max(1, round(0.01 * len(a)))
        rows.append((s, len(x), (np.diff(v, axis=1) == 0).all(1).mean(), moved.mean(), a[:k].sum() / a.sum(), x.mean(), x.std(ddof=1) / len(x) ** 0.5, np.delete(x, np.abs(x).argmax()).mean()))
    return pl.DataFrame(rows, orient="row", schema=["segment", "n", "never_changed_after_d7", "changed_after_start", "top1pct_share_abs", "mean_later_change", "se", "mean_without_top_user"])


def early_signal(start=30, end=120, b=2000):
    """Later activity and later value by early behaviour (any change D7-D30) and by D30 value band."""
    rng, rows = np.random.default_rng(SEED), []
    hs = [h for h in HORIZONS if h <= end]
    i = hs.index(start)
    for s in MAIN + ["all"]:
        v = _strict(s, end)
        early = (np.diff(v[:, : i + 1], axis=1) != 0).any(1)
        later = (np.diff(v[:, i:], axis=1) != 0).any(1)
        x, v30 = v[:, -1] - v[:, i], v[:, i]
        groups = [("idle D7-30", ~early), ("active D7-30", early), ("D30 value <0", v30 < 0), ("D30 value 0-5", (v30 >= 0) & (v30 < 5)),
                  ("D30 value 5-20", (v30 >= 5) & (v30 < 20)), ("D30 value 20+", v30 >= 20)]
        for name, m in groups:
            y = x[m]
            if len(y) < 20:
                continue
            bs = [y[j].mean() for j in _boot(len(y), b, rng)]
            rows.append((s, name, len(y), later[m].mean(), *_wilson(later[m].sum(), len(y)), y.mean(), *np.quantile(bs, [0.025, 0.975]), np.delete(y, np.abs(y).argmax()).mean()))
    return pl.DataFrame(rows, orient="row", schema=["segment", "group", "n", "p_later_active", "p_lo", "p_hi", "mean_later_change", "lo", "hi", "without_top_user"])


def growth_decomposition():
    """Market C growth between supported horizons = paired change in the same users + change in who is included."""
    c, rows = load_c(), []
    for s in MAIN:
        d = c.filter(pl.col("segment") == s)
        for a, b in INTERVALS:
            A, B = d[f"vtd_d{a}"].drop_nulls(), d.filter(pl.col("days_observed") >= b)
            if len(B) < THRESHOLD:
                break
            paired = (B[f"vtd_d{b}"] - B[f"vtd_d{a}"]).mean()
            rows.append((s, a, b, B[f"vtd_d{b}"].mean() - A.mean(), paired, B[f"vtd_d{a}"].mean() - A.mean()))
    return pl.DataFrame(rows, orient="row", schema=["segment", "from", "to", "curve_change", "paired_change", "cohort_mix_change"])


# --- 3. Reference curves and transfer ------------------------------------------------

def _curve(ref, market, seg):
    g = ref.filter((pl.col("market") == market) & (pl.col("segment") == seg) & pl.col("supported")).sort("horizon_days")
    return dict(zip(g["horizon_days"], g["vtd"]))


def reference_steps():
    """Per supported A/B curve: flat steps, largest step share, and the user-mix gap that alone would explain growth."""
    ref, rows = load_ref(), []
    for (m, s), g in ref.filter(pl.col("supported")).sort("horizon_days").group_by(["market", "segment"], maintain_order=True):
        if len(g) < 3:
            continue
        v, n, h = g["vtd"].to_numpy(), g["ftd_count"].to_numpy(), g["horizon_days"].to_numpy()
        inc = np.diff(v)
        keep = n[-1] / n[0]
        rows.append((m, s, int(h[-1]), len(inc), int((inc == 0).sum()), inc.max() / (v[-1] - v[0]), f"D{h[inc.argmax()]}-D{h[inc.argmax() + 1]}",
                     1 - keep, (v[-1] - v[0]) / (1 - keep)))
    return pl.DataFrame(rows, orient="row", schema=["market", "segment", "last_horizon", "steps", "flat_steps", "largest_step_share", "largest_step", "users_lost_share", "mix_gap_to_explain_all"])


def level_comparison(b=2000):
    """Market C raw mean vs supported A/B cells: ratio and additive gap with 95% user bootstrap intervals."""
    ref, c, rng, rows = load_ref(), load_c(), np.random.default_rng(SEED), []
    for s in MAIN:
        d = c.filter(pl.col("segment") == s)
        for h in HORIZONS:
            x = d[f"vtd_d{h}"].drop_nulls().to_numpy()
            if len(x) < THRESHOLD:
                break
            bs = np.array([x[j].mean() for j in _boot(len(x), b, rng)])
            lo, hi = np.quantile(bs, [0.025, 0.975])
            for m in "AB":
                r = _curve(ref, m, s).get(h)
                if r:
                    rows.append((s, m, h, len(x), x.mean(), r, x.mean() / r, lo / r, hi / r, x.mean() - r, lo - r, hi - r))
    return pl.DataFrame(rows, orient="row", schema=["segment", "market", "horizon", "n_c", "c", "ref", "ratio", "ratio_lo", "ratio_hi", "gap", "gap_lo", "gap_hi"])


def shape_drift(b=2000):
    """H5: change in C/reference ratio from D30 (and D7) to the last overlap. Supported only if the 95% interval is within +/-25%.

    Users are resampled whole, keeping horizons paired. nonpositive_share: resamples where the ratio is undefined.
    """
    ref, c, rng, rows = load_ref(), load_c(), np.random.default_rng(SEED), []
    for s in MAIN:
        d = c.filter(pl.col("segment") == s)
        v = d.select([f"vtd_d{h}" for h in HORIZONS]).to_numpy()
        cnt = (~np.isnan(v)).sum(0)
        ok = [h for h, n in zip(HORIZONS, cnt) if n >= THRESHOLD]
        means = np.array([np.nanmean(v[j][:, : len(ok)], axis=0) for j in _boot(len(v), b, rng)])
        point = np.nanmean(v[:, : len(ok)], axis=0)
        for m in "AB":
            r = _curve(ref, m, s)
            both = [h for h in ok if h in r]
            if len(both) < 3:
                continue
            e = both[-1]
            for base in (7, 30):
                i, j = HORIZONS.index(base), HORIZONS.index(e)
                k = r[base] / r[e]
                good = (means[:, i] > 0) & (means[:, j] > 0)
                q = np.quantile(np.where(good, means[:, j] / np.where(good, means[:, i], 1) * k, np.nan)[good], [0.025, 0.975])
                est = point[j] / point[i] * k if point[j] > 0 and point[i] > 0 else None
                bad = 1 - good.mean()
                rows.append((s, m, base, e, est, *q, bad, "supported" if bad < 0.025 and q[0] >= 0.75 and q[1] <= 1.25 else "rejected" if bad < 0.025 and (q[0] > 1.25 or q[1] < 0.75) else "undecided"))
    return pl.DataFrame(rows, orient="row", schema=["segment", "market", "from", "to", "ratio_change", "lo", "hi", "nonpositive_share", "H5"])


def transfer(base=30, end=180):
    """Every A/B growth comparison, matched and mismatched. error_factor >= 1; 1 is a perfect shape match."""
    ref, rows = load_ref(), []
    g = {(m, s): _curve(ref, m, s)[end] / _curve(ref, m, s)[base] for m in "AB" for s in PAIRS}
    for src, dst in ("AB", "BA"):
        for t in PAIRS:
            for s in PAIRS:
                e = np.log(g[src, s] / g[dst, t])
                rows.append((src, dst, t, s, s == t, g[dst, t], g[src, s], float(np.exp(abs(e)))))
    return pl.DataFrame(rows, orient="row", schema=["from_market", "to_market", "target", "shape_used", "matched", "actual_growth", "predicted_growth", "error_factor"])


def transfer_summary(base=30, ends=(90, 120, 150, 180, 210)):
    """Matched vs mismatched typical error per end horizon, with the market-wide steepness gap removed as well.

    perm_rank: how many of the 24 possible segment pairings fit at least as well as the true one, after removing that gap.
    """
    from itertools import permutations
    ref, rows = load_ref(), []
    for e in ends:
        a, b = (np.array([np.log(_curve(ref, m, s)[e] / _curve(ref, m, s)[base]) for s in PAIRS]) for m in "AB")
        sse = lambda p: ((b[list(p)] - a - (b - a).mean()) ** 2).sum()
        off = np.abs(b[:, None] - a)[~np.eye(4, dtype=bool)]
        rows.append((e, float(np.exp(np.abs(b - a).mean())), float(np.exp(off.mean())), float(np.exp((b - a).mean())), int((b > a).sum()),
                     float(np.exp(np.abs(b - a - (b - a).mean()).mean())), sum(sse(p) <= sse(range(4)) + 1e-12 for p in permutations(range(4)))))
    return pl.DataFrame(rows, orient="row", schema=["end", "matched_error", "mismatched_error", "b_over_a_growth", "b_steeper_of_4", "matched_error_gap_removed", "perm_rank_of_24"])


if __name__ == "__main__":
    pl.Config.set_tbl_rows(200); pl.Config.set_tbl_cols(30); pl.Config.set_tbl_width_chars(230); pl.Config.set_float_precision(3)
    pl.Config.set_tbl_formatting("ASCII_MARKDOWN"); pl.Config.set_tbl_hide_column_data_types(True)
    for f in (lag_evidence, lag_d7_zero, maturity_impact, unit_structure, activity, fixed_cohort, equal_windows, transitions, cohort_activity, d7_median_by_age, concentration, early_signal,
              growth_decomposition, reference_steps, level_comparison, shape_drift, transfer, transfer_summary):
        print(f"\n== {f.__name__}"); print(f())
