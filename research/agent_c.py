"""Agent C, decision challenge. Registered experiment X3 plus arithmetic on existing results.

X3: how much growth can the 13-day value lag hide in each official mean, and how much of the official-settled gap is only who is counted?
Run: uv run python research/agent_c.py   (about 2 seconds, one process)
"""
import numpy as np
import polars as pl

from common import HORIZONS, ROOT, SEED, THRESHOLD
from models import production_curve
from validation import MAIN, load_users, official_counts

LAG = 13
REPS = 4000
DAYS = np.array(HORIZONS, float)
PREV = np.r_[0.0, DAYS[:-1]]


def ids() -> np.ndarray:
    return pl.read_parquet(ROOT / "data/market_c_user_level.parquet")["user_id"].to_numpy()


def boot_means(x: np.ndarray, rng, reps=REPS) -> np.ndarray:
    """Bootstrap means of x, resampling users."""
    return np.array([x[rng.integers(0, len(x), len(x))].mean() for _ in range(reps)])


def x3(u) -> pl.DataFrame:
    """One row per official cell (>= 500 users with days_observed >= n)."""
    rng, rows = np.random.default_rng(SEED), []
    for s in MAIN:
        k = u.segment == s
        age, val = u.observed[k], u.value[k]
        for j, h in enumerate(HORIZONS):
            off = age >= h
            if off.sum() < THRESHOLD:
                continue
            done = age >= h + LAG
            cut = off & ~done
            v, w = val[off, j], cut.sum() / off.sum()
            # settled users' own change over the interval ending at h (from zero at D0 for D7)
            inc = val[done, j] - (val[done, j - 1] if j else 0.0)
            b = boot_means(inc, rng) / (h - PREV[j])
            g = inc.mean() / (h - PREV[j])
            worst = float(np.abs(np.quantile(b, [.025, .975])).max())
            se = v.std(ddof=1) / np.sqrt(len(v))
            days = min(LAG, h)
            short = np.minimum(h + LAG - age[cut], h)  # days each cut-off user is missing
            official, settled = v.mean(), val[done, j].mean()
            miss, upper, actual = w * days * g, w * days * worst, w * short.mean() * g if cut.any() else 0.0
            # supplementary: spread of the unseen changes themselves, if they behave like settled users' changes
            upper_actual = w * short.mean() * worst if cut.any() else 0.0
            sv = np.delete(v, np.abs(v - official).argmax())  # sensitivity only: standard error without the most influential user
            se1 = sv.std(ddof=1) / np.sqrt(len(sv))
            unseen_sd = np.sqrt(cut.sum() * short.mean() / (h - PREV[j])) * inc.std(ddof=1) / off.sum() if cut.any() else 0.0
            # check on the even-growth assumption: each cut-off user misses the settled users' mean curve from day age-13 to h
            curve = np.r_[0.0, val[done, :j + 1].mean(0)]
            across = (settled - np.interp(age[cut] - LAG, np.r_[0.0, DAYS[:j + 1]], curve)).sum() / off.sum() if cut.any() else 0.0
            rows.append({"segment": s, "horizon": h, "official_n": int(off.sum()), "settled_n": int(done.sum()), "unsettled_share": w,
                         "official_mean": official, "settled_mean": settled, "official_se": se, "settled_se": val[done, j].std(ddof=1) / np.sqrt(done.sum()),
                         "daily_growth": g, "mean_days_short": float(short.mean()) if cut.any() else 0.0,
                         "missing_growth_13d": miss, "missing_growth_upper": upper, "missing_growth_actual_days": actual,
                         "ratio_to_se": abs(miss) / se, "ratio_upper_to_se": upper / se, "ratio_actual_to_se": abs(actual) / se,
                         "missing_growth_along_curve": across, "ratio_along_curve_to_se": abs(across) / se,
                         "missing_growth_upper_actual_days": upper_actual, "ratio_upper_actual_to_se": upper_actual / se, "ratio_upper_to_se_without_top_user": upper / se1,
                         "breaks_rule_point": abs(miss) > se / 4, "breaks_rule_upper": upper > se / 4,
                         "settled_minus_official": settled - official, "lag_part": actual, "composition_part": settled - official - actual,
                         "unseen_change_sd": unseen_sd, "unseen_sd_to_se": unseen_sd / se,
                         "official_rmse_worst": np.hypot(se, upper), "official_beats_settled_worst": np.hypot(se, upper) < val[done, j].std(ddof=1) / np.sqrt(done.sum())})
    return pl.DataFrame(rows)


def drivers(u, names, s, h, top=5) -> None:
    """Which users create the settled-minus-official gap, by leaving each one out of both means."""
    j, k = HORIZONS.index(h), (u.segment == s) & (u.observed >= h)
    v, age, name = u.value[k, j], u.observed[k], names[k]
    prev = u.value[k, j - 1]
    done = age >= h + LAG
    gap = v[done].mean() - v.mean()
    print(f"\n{s} D{h}: official {v.mean():.2f} (n={len(v)}), settled {v[done].mean():.2f} (n={done.sum()}), gap {gap:.2f}")
    move = np.array([gap - (np.delete(v, i)[np.delete(done, i)].mean() - np.delete(v, i).mean()) for i in range(len(v))])
    for i in np.argsort(-np.abs(move))[:top]:
        keep = np.arange(len(v)) != i
        print(f"  {name[i]} age {age[i]} short {max(0, h + LAG - age[i])}d, D{HORIZONS[j-1]} {prev[i]:.0f} -> D{h} {v[i]:.0f}; adds {move[i]:+.2f} to gap; "
              f"without: official {v[keep].mean():.2f}, settled {v[keep & done].mean():.2f}")


def constraints(u) -> pl.DataFrame:
    """Production rule on official means, one step at a time."""
    rows = []
    for s in MAIN:
        n = official_counts(u, s)
        b = int(np.flatnonzero(n >= THRESHOLD)[-1])
        k = u.segment == s
        m = np.array([u.value[k & (u.observed >= h), j].mean() for j, h in enumerate(HORIZONS[:b + 1])])
        y, d, t = np.maximum.accumulate(m), DAYS[:b + 1], DAYS[b + 1:]
        line = lambda c: np.polyval(np.polyfit(d, c, 1), t)
        raw, run = line(m), line(y)
        full = production_curve(d, y[None], t)[0]
        rows.append({"segment": s, "base": HORIZONS[b], "base_mean": m[-1], "lift_at_base": y[-1] - m[-1], "max_lift": (y - m).max(), "max_lift_at": HORIZONS[int((y - m).argmax())],
                     "cells_lifted": int((y - m > 1e-9).sum()), "slope_raw": np.polyfit(d, m, 1)[0], "slope_runmax": np.polyfit(d, y, 1)[0],
                     "d360_line_raw": raw[-1], "d360_line_runmax": run[-1], "d360_production": full[-1],
                     "production_minus_base": full[-1] - m[-1], "cells_floor_binds": int((run < 0).sum()), "cells_floor_binds_raw": int((raw < 0).sum()),
                     "final_max_lift": float((full - np.maximum(run, 0)).max())})
    return pl.DataFrame(rows)


def near_threshold(u) -> pl.DataFrame:
    """Same-user change after the last supported official cell, for cells with 100-499 official users. Descriptive."""
    rng, rows = np.random.default_rng(SEED + 1), []
    for s in MAIN:
        n = official_counts(u, s)
        b = int(np.flatnonzero(n >= THRESHOLD)[-1])
        k = u.segment == s
        level = u.value[k & (u.observed >= HORIZONS[b]), b].mean()
        for j in range(b + 1, len(HORIZONS)):
            keep = k & (u.observed >= HORIZONS[j])
            if keep.sum() < 100:
                continue
            c = u.value[keep, j] - u.value[keep, b]
            lo, hi = np.quantile(boot_means(c, rng), [.05, .95])
            rows.append((s, HORIZONS[b], HORIZONS[j], int(keep.sum()), level, u.value[keep, b].mean(), u.value[keep, j].mean(), c.mean(), lo, hi))
    return pl.DataFrame(rows, orient="row", schema=["segment", "base", "horizon", "n", "base_mean_all", "base_mean_these_users", "mean", "paired_change", "lo90", "hi90"])


def official_fragility(u) -> pl.DataFrame:
    """The project's fragility rule, applied to official means. Also the plain test: does one user flip the sign?"""
    rows = []
    for s in MAIN:
        for j, h in enumerate(HORIZONS):
            v = u.value[(u.segment == s) & (u.observed >= h), j]
            if len(v) < THRESHOLD:
                continue
            d2 = (v - v.mean()) ** 2
            i = d2.argmax()
            wo, share = np.delete(v, i).mean(), d2[i] / d2.sum()
            rows.append((s, h, v.mean(), wo, share, share > .25, wo * v.mean() < 0, abs(wo - v.mean()) > .25 * abs(v.mean())))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "mean", "without_top", "var_share", "rule_share", "sign_flip", "moves_25pct"])


def paired_vs_mature(u) -> pl.DataFrame:
    """Precision of summed paired increments against the official mean at the last official horizon, same user resamples."""
    rng, rows = np.random.default_rng(SEED + 2), []
    for s in MAIN:
        n = official_counts(u, s)
        b = int(np.flatnonzero(n >= THRESHOLD)[-1])
        k = u.segment == s
        age, val = u.observed[k], u.value[k][:, :b + 1]
        ok = age[:, None] >= np.array(HORIZONS[:b + 1])
        steps = np.diff(np.c_[np.zeros(len(val)), val], axis=1) * ok
        mature = np.where(ok[:, b], val[:, b], 0.0)

        def est(i):
            c = ok[i].sum(0)
            return (steps[i].sum(0) / c).sum(), mature[i].sum() / c[b]
        point = est(np.arange(len(val)))
        r = np.array([est(rng.integers(0, len(val), len(val))) for _ in range(800)])
        rows.append((s, HORIZONS[b], point[1], point[0], r[:, 1].std(), r[:, 0].std(), (r[:, 0] - r[:, 1]).std()))
    return pl.DataFrame(rows, orient="row", schema=["segment", "base", "mature", "paired", "se_mature", "se_paired", "se_difference"])


def backtest_by_lead() -> pl.DataFrame:
    """Existing E1 errors for flat and log, by segment and lead. No new model runs."""
    return (pl.read_csv(ROOT / "results/e1_cells.csv").filter(pl.col("model").is_in(["flat", "log"]))
            .group_by("model", "segment", "lead").agg(pl.len(), (pl.col("error") ** 2).mean().sqrt().alias("rmse"), pl.col("error").mean().alias("bias")).sort("model", "segment", "lead"))


def main():
    pl.Config.set_tbl_rows(80), pl.Config.set_tbl_cols(40), pl.Config.set_tbl_width_chars(250), pl.Config.set_float_precision(3)
    u, names = load_users(), ids()
    t = x3(u)
    t.write_csv(ROOT / "results/x3_lag_effect.csv", float_precision=4)
    print(t.select("segment", "horizon", "official_n", "settled_n", "official_mean", "settled_mean", "official_se", "settled_se", "missing_growth_13d", "missing_growth_upper",
                   "ratio_to_se", "ratio_upper_to_se", "ratio_actual_to_se", "composition_part", "unseen_sd_to_se"))
    print("cells", t.height, "| break rule: point", t["breaks_rule_point"].sum(), "upper", t["breaks_rule_upper"].sum())
    for s, h in (("aurora", 180), ("cobalt", 150), ("borealis", 150)):
        drivers(u, names, s, h)
    print("official beats settled even with the worst-case bias:", t["official_beats_settled_worst"].sum(), "| not:", t.filter(~pl.col("official_beats_settled_worst")).select("segment", "horizon").rows())
    print(t.filter(pl.col("breaks_rule_upper")).select("segment", "horizon", "official_mean", "missing_growth_13d", "missing_growth_upper", "missing_growth_actual_days", "ratio_to_se", "ratio_upper_to_se", "ratio_actual_to_se", "ratio_upper_actual_to_se", "breaks_rule_point"))
    print(t.filter(pl.col("horizon") >= 40).select(pl.col("ratio_to_se", "ratio_upper_to_se", "ratio_upper_actual_to_se", "ratio_upper_to_se_without_top_user").max()))
    print(t.filter(pl.col("horizon") >= 40).sort("ratio_upper_to_se_without_top_user", descending=True).select("segment", "horizon", "ratio_upper_to_se", "ratio_upper_actual_to_se", "ratio_upper_to_se_without_top_user").head(8))
    print("above a quarter of SE when growth follows the settled curve:", t.filter(pl.col("ratio_along_curve_to_se") > .25).select("segment", "horizon", "missing_growth_along_curve", "ratio_along_curve_to_se").rows())
    f = official_fragility(u)
    print(f, f.select(pl.col("rule_share", "sign_flip", "moves_25pct").sum()))
    print(paired_vs_mature(u))
    print(constraints(u))
    print(near_threshold(u))
    print(backtest_by_lead())


if __name__ == "__main__":
    main()
