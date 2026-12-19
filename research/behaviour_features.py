"""Behavioural feature investigation (B1-B5). Exploratory and retrospective; fits no forecasting model.

A "change" is at least one net VTD change between two horizons. It is not a bet, a login or a cash-out.
Run from the project root: uv run python research/behaviour_features.py
"""
import numpy as np
import polars as pl
from scipy.stats import norm, rankdata

from common import HORIZONS, ROOT, SEED
from validation import MAIN, load_users

H = np.array(HORIZONS)
LAG = 13
LARGE, LARGE_ALT = 100.0, 50.0  # net VTD movement; set from the marginal distribution, before any feature was tested
EPS = 1e-9
REPS = 1000
OUT = ROOT / "results"
# extra = needs at least two changing intervals, and is also adjusted for how many there were
EXTRA = {"concentration", "sign_reversal"}


def window(u, cut, end, rule):
    """Users in the four main segments mature (and, if settled, past the lag) for the whole window."""
    keep = np.isin(u.segment, MAIN) & (u.observed >= end + (LAG if rule == "settled" else 0))
    d = u.take(keep)
    old = np.zeros(len(d.segment), bool)
    for s in MAIN:
        m = d.segment == s
        old[m] = d.observed[m] > np.median(d.observed[m])
    i, j = HORIZONS.index(cut), HORIZONS.index(end)
    return d, old, d.value[:, : i + 1], d.value[:, i : j + 1]


def features(v, cut):
    """v: users x horizons D7..cut. Nothing after the cutoff is read."""
    h = H[: v.shape[1]]
    d = np.diff(v, axis=1)
    on = np.abs(d) > EPS
    d = np.where(on, d, 0.0)
    rate = d / np.diff(h)  # per day: assumes value accrues evenly within an interval
    move = np.abs(d).sum(1)
    last = np.where(on, h[1:], 7).max(1)
    half = 20 if cut == 30 else 30  # splits the early window in two
    a, b = h[1:] <= half, h[1:] > half
    ra, rb = d[:, a].sum(1) / (half - 7), d[:, b].sum(1) / (cut - half)
    ma, mb = np.abs(d[:, a]).sum(1) / (half - 7), np.abs(d[:, b]).sum(1) / (cut - half)
    rev = np.zeros(len(v))
    prev = np.zeros(len(v))
    for k in range(d.shape[1]):
        s = np.sign(d[:, k])
        rev += (s * prev) < 0
        prev = np.where(s != 0, s, prev)
    f = {
        "abs_vtd": np.abs(v[:, -1]), "vtd": v[:, -1], "abs_vtd_d7": np.abs(v[:, 0]),
        "abs_movement": move, "largest_change": np.abs(d).max(1), "n_changes": on.sum(1).astype(float),
        "recency": -(cut - last).astype(float),  # higher = more recent
        "concentration": np.divide(np.abs(d).max(1), move, out=np.ones(len(v)), where=move > 0),
        "gains": np.clip(d, 0, None).sum(1), "losses": -np.clip(d, None, 0).sum(1), "net_growth": d.sum(1),
        "sign_reversal": rev, "volatility": rate.std(1), "slowing_net": ra - rb, "slowing_movement": ma - mb,
    }
    return f, on


def outcomes(v, large=LARGE):
    d = np.diff(v, axis=1)
    on = np.abs(d) > EPS
    net, move = v[:, -1] - v[:, 0], np.where(on, np.abs(d), 0).sum(1)
    some = on.any(1)
    return {
        "any_change": some.astype(float), "n_changes_later": on.sum(1).astype(float), "movement": move,
        "size_if_moved": np.where(some, move, np.nan), "net": net,
        "gain_if_moved": np.where(some & (np.abs(net) > EPS), (net > 0).astype(float), np.nan),
        "large_gain": (net >= large).astype(float), "large_loss": (net <= -large).astype(float),
    }


def resid_ranks(x, y, controls, seg):
    """Ranks within segment, with ranked controls removed. Returns standardised residuals."""
    rx, ry = np.zeros(len(x)), np.zeros(len(x))
    for s in np.unique(seg):
        m = seg == s
        if m.sum() < 15:
            continue
        Z = np.column_stack([np.ones(m.sum())] + [rankdata(c[m]) / m.sum() for c in controls])
        for r, a in ((rx, x), (ry, y)):
            q = rankdata(a[m]) / m.sum()
            r[m] = q - Z @ np.linalg.lstsq(Z, q, rcond=None)[0]
    return rx, ry


def corr(rx, ry, w=None):
    if w is None:
        den = np.sqrt((rx**2).sum() * (ry**2).sum())
        return (rx * ry).sum() / den if den > 1e-12 else np.nan
    return (w @ (rx * ry)) / np.sqrt((w @ rx**2) * (w @ ry**2))


def auc(x, y, seg):
    num = den = 0.0
    for s in np.unique(seg):
        m = seg == s
        n1, n0 = (y[m] == 1).sum(), (y[m] == 0).sum()
        if n1 and n0:
            num += rankdata(x[m])[y[m] == 1].sum() - n1 * (n1 + 1) / 2
            den += n1 * n0
    return num / den if den else np.nan


def adjust(p):
    p = np.asarray(p)
    o = np.argsort(p)
    n = len(p)
    holm, bh = np.empty(n), np.empty(n)
    holm[o] = np.minimum(1, np.maximum.accumulate(p[o] * (n - np.arange(n))))
    bh[o] = np.minimum(1, np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1])
    return holm, bh


def test_features(u, cut, end, rule, large, group, rng):
    d, old, early, late = window(u, cut, end, rule)
    f, on = features(early, cut)
    y = outcomes(late, large)
    base = on.any(1) if group == "changed" else np.ones(len(old), bool)
    rows, draws = [], {}
    for fn, x in f.items():
        for yn, t in y.items():
            m = base & np.isfinite(t) & ((f["n_changes"] >= 2) if fn in EXTRA else True)
            # group "all": no controls. "changed": beyond the known split and signed and absolute VTD at the cutoff.
            # abs_vtd is adjusted for signed VTD only, and vtd for absolute VTD only.
            c = [] if group == "all" else [f[k][m] for k in ("vtd", "abs_vtd") if k != fn]
            c += [f["n_changes"][m]] if fn in EXTRA else []
            seg, o = d.segment[m], old[m]
            rx, ry = resid_ranks(x[m], t[m], c, seg)
            r, n = corr(rx, ry), int(m.sum())
            infl = np.argsort(-np.sign(r) * rx * ry)  # users who push the effect hardest in its own direction
            if n not in draws:
                draws[n] = rng.multinomial(n, np.full(n, 1 / n), REPS).astype(float)
            b = corr(rx, ry, draws[n])
            se = np.nanstd(b)
            per = [corr(rx[seg == s], ry[seg == s]) for s in MAIN]
            co = [corr(*resid_ranks(x[m][k], t[m][k], [a[k] for a in c], seg[k])) for k in (o, ~o)]
            binary = set(np.unique(t[m])) <= {0.0, 1.0}
            rows.append({
                "cutoff": cut, "end": end, "rule": rule, "large": large, "group": group, "feature": fn, "outcome": yn,
                "n": n, "events": int(t[m].sum()) if binary else None, "rho": r,
                "lo95": np.nanquantile(b, 0.025), "hi95": np.nanquantile(b, 0.975), "p": 2 * norm.sf(abs(r) / se),
                "auc": auc(x[m], t[m], seg) if binary else None,
                **{f"rho_{s}": v for s, v in zip(MAIN, per)}, "rho_older": co[0], "rho_newer": co[1],
                "segments_same_sign": int(sum(np.sign(v) == np.sign(r) for v in per)),
                **{f"rho_drop{k}": corr(*(np.delete(a, infl[:k]) for a in (rx, ry))) for k in (1, 5, 10)},
            })
    t = pl.DataFrame(rows, infer_schema_length=None)
    holm, bh = adjust(t["p"].to_numpy())
    return t.with_columns(p_holm=holm, q_bh=bh)


def boot_mean(x, rng, reps=2000):
    w = rng.multinomial(len(x), np.full(len(x), 1 / len(x)), reps)
    return np.quantile(w @ x / len(x), [0.025, 0.975])


def grouped(u, cut, end, rule, rng):
    """Outcomes by early movement (no change, then thirds among changed users within segment) and by number of early changes."""
    d, _, early, late = window(u, cut, end, rule)
    f, on = features(early, cut)
    y = outcomes(late)
    g = np.zeros(len(d.segment), int)
    for s in MAIN:
        m = (d.segment == s) & on.any(1)
        g[m] = 1 + np.minimum((rankdata(f["abs_movement"][m], "ordinal") - 1) * 3 // m.sum(), 2)
    count = on.sum(1)
    top = 3 if cut == 30 else 6
    sets = [("movement", nm, g == k) for k, nm in enumerate(["no change", "low", "middle", "high"])]
    sets += [("number of changes", str(k), count == k) for k in range(top + 1)]
    rows = []
    for s in ["all", *MAIN]:
        for by, name, member in sets:
            m = member & ((d.segment == s) | (s == "all"))
            for yn in ("any_change", "n_changes_later", "movement", "net", "gain_if_moved", "large_gain", "large_loss"):
                x = y[yn][m]
                x = x[np.isfinite(x)]
                if len(x) < 12:
                    continue
                lo, hi = boot_mean(x, rng)
                o = np.argsort(-np.abs(x - x.mean()))
                rows.append({"cutoff": cut, "end": end, "rule": rule, "segment": s, "grouped_by": by, "group": name, "outcome": yn,
                             "n": len(x), "mean": x.mean(), "lo95": lo, "hi95": hi, "median": float(np.median(x)),
                             "sd": x.std(), **{f"mean_drop{q}": np.delete(x, o[:q]).mean() for q in (1, 5, 10)}})
        # Does size add to the mean beyond the known split? Highest third minus the rest of the changed users.
        in_s = (d.segment == s) | (s == "all")
        x1, x0 = y["net"][in_s & (g == 3)], y["net"][in_s & ((g == 1) | (g == 2))]
        w1, w0 = (rng.multinomial(len(z), np.full(len(z), 1 / len(z)), 2000) @ z / len(z) for z in (x1, x0))
        lo, hi = np.quantile(w1 - w0, [.025, .975])
        both, hi_flag = np.r_[x1, x0], np.r_[np.ones(len(x1), bool), np.zeros(len(x0), bool)]
        o = np.argsort(-np.abs(both))
        drop = {}
        for q in (1, 5, 10):
            z, h = np.delete(both, o[:q]), np.delete(hi_flag, o[:q])
            drop[f"mean_drop{q}"] = z[h].mean() - z[~h].mean()
        rows.append({"cutoff": cut, "end": end, "rule": rule, "segment": s, "grouped_by": "movement", "group": "high minus low and middle",
                     "outcome": "net", "n": len(both), "mean": x1.mean() - x0.mean(), "lo95": lo, "hi95": hi, "median": None,
                     "sd": None, **drop})
    return pl.DataFrame(rows, infer_schema_length=None)


def strata_test(u, cut, end, rng):
    """B4: early size vs later outcomes among users with the same exact pattern of changing intervals,
    and the reverse: number and recency of changes, adjusted for early size."""
    d, old, early, late = window(u, cut, end, "settled")
    f, on = features(early, cut)
    y = outcomes(late)
    code = on @ (2 ** np.arange(on.shape[1]))
    ch = on.any(1)
    rows = []

    def add(label, x, t, m, controls, strata):
        rx, ry = resid_ranks(x[m], t[m], [c[m] for c in controls], strata[m])
        n = int(m.sum())
        b = corr(rx, ry, rng.multinomial(n, np.full(n, 1 / n), REPS).astype(float))
        rows.append({"cutoff": cut, "test": label, "outcome": yn, "n": n, "rho": corr(rx, ry),
                     "lo95": np.quantile(b, .025), "hi95": np.quantile(b, .975),
                     **{f"rho_{s}": corr(rx[d.segment[m] == s], ry[d.segment[m] == s]) for s in MAIN},
                     "rho_older": corr(rx[old[m]], ry[old[m]]), "rho_newer": corr(rx[~old[m]], ry[~old[m]])})

    pat = np.array([f"{s}{c}" for s, c in zip(d.segment, code)])
    size = f["abs_movement"]
    for yn in ("any_change", "n_changes_later", "movement", "size_if_moved", "net", "gain_if_moved", "large_gain", "large_loss"):
        t = y[yn]
        m = ch & np.isfinite(t)
        add("early movement, same change pattern", size, t, m, [], pat)
        add("abs VTD, same change pattern", f["abs_vtd"], t, m, [], pat)
        add("number of changes, given movement and VTD", f["n_changes"], t, m, [size, f["abs_vtd"], f["vtd"]], d.segment)
        add("recency, given movement, VTD and number", f["recency"], t, m, [size, f["abs_vtd"], f["vtd"], f["n_changes"]], d.segment)
        add("abs VTD at D7, users with no early change", f["abs_vtd_d7"], t, ~ch & np.isfinite(t), [], d.segment)
        for fn in ("abs_vtd", "largest_change", "gains", "losses", "sign_reversal", "volatility", "slowing_net", "slowing_movement", "concentration"):
            c = [size] + [f[k] for k in ("vtd", "abs_vtd") if k != fn]
            add(f"{fn}, same change pattern, given movement and VTD", f[fn], t, m, c, pat)
    return pl.DataFrame(rows)


def frequency_null(u, rng, reps=300):
    """B2: do users differ in change frequency and concentration beyond a common process? D7-D120, 8 intervals."""
    d, old, v, _ = window(u, 120, 120, "settled")
    x = np.diff(v, axis=1)
    on = np.abs(x) > EPS
    rows, conc = [], []
    for s in MAIN:
        m = d.segment == s
        for cohort, mm in (("all", m), ("older", m & old), ("newer", m & ~old)):
            a, size = on[mm], np.abs(x[mm])
            n, J = a.shape
            p = a.mean(0)
            # shared transition probabilities: P(change | changed or not in the previous interval)
            p1 = [a[a[:, j - 1], j].mean() for j in range(1, J)]
            p0 = [a[~a[:, j - 1], j].mean() for j in range(1, J)]

            def simulate(kind):
                r = rng.random((n, J))
                if kind == "independent":
                    return r < p
                z = np.zeros((n, J), bool)
                z[:, 0] = r[:, 0] < p[0]
                for j in range(1, J):
                    z[:, j] = r[:, j] < np.where(z[:, j - 1], p1[j - 1], p0[j - 1])
                return z

            def stats(z):
                k = z.sum(1)
                return np.r_[k.var(), [(k == i).mean() for i in range(J + 1)], (k >= 5).mean()]

            names = ["variance"] + [f"share_{i}" for i in range(J + 1)] + ["share_5plus"]
            ob = stats(a)
            for kind in ("independent", "markov"):
                sim = np.array([stats(simulate(kind)) for _ in range(reps)])
                for i, nm in enumerate(names):
                    rows.append({"segment": s, "cohort": cohort, "n": n, "null": kind, "statistic": nm, "observed": ob[i],
                                 "null_mean": sim[:, i].mean(), "null_lo95": np.quantile(sim[:, i], .025),
                                 "null_hi95": np.quantile(sim[:, i], .975)})
            if cohort != "all":
                continue
            # Sizes: keep who changed and when; deal sizes out again among changes in the same interval.
            k = a.sum(1)
            rk = np.full(a.shape, np.nan)
            for j in range(J):
                rk[a[:, j], j] = rankdata(size[a[:, j], j]) / a[:, j].sum()

            def size_stats(sz, ranks):
                tot = np.where(a, sz, 0).sum(1)
                share = np.where(a, sz, 0).max(1) / np.where(tot > 0, tot, 1)
                mr = np.nansum(ranks, 1) / np.maximum(k, 1)
                multi = k >= 2
                e = ranks - 0.5
                pair = (np.nansum(e, 1) ** 2 - np.nansum(e**2, 1))[multi].sum() / (k * (k - 1))[multi].sum()
                q = rankdata(k[k > 0])
                return np.r_[[share[k == i].mean() if (k == i).sum() >= 10 else np.nan for i in range(2, 6)],
                             pair / np.nanvar(e), np.corrcoef(q, rankdata(mr[k > 0]))[0, 1],
                             np.sort(tot)[-max(1, n // 100):].sum() / tot.sum(),
                             ((sz >= LARGE) & a)[k <= 2].sum() / max(1, ((sz >= LARGE) & a).sum()),
                             (((sz >= LARGE) & a).sum(1) >= 2).sum() / max(1, (((sz >= LARGE) & a).any(1)).sum())]

            nm2 = [f"top_share_{i}_changes" for i in range(2, 6)] + ["size_correlation_within_user", "frequency_vs_size_rank", "top_1pct_share",
                   "large_changes_held_by_users_with_1_or_2_changes", "users_with_a_large_change_who_have_another"]
            ob = size_stats(size, rk)
            sim = []
            for _ in range(reps):
                sz, r2 = size.copy(), rk.copy()
                for j in range(J):
                    idx = np.flatnonzero(a[:, j])
                    q = rng.permutation(idx)
                    sz[idx, j], r2[idx, j] = size[q, j], rk[q, j]
                sim.append(size_stats(sz, r2))
            sim = np.array(sim)
            for i, nm in enumerate(nm2):
                conc.append({"segment": s, "statistic": nm, "observed": ob[i], "null_mean": sim[:, i].mean(),
                             "null_lo95": np.quantile(sim[:, i], .025), "null_hi95": np.quantile(sim[:, i], .975)})
    return pl.DataFrame(rows), pl.DataFrame(conc, nan_to_null=True)


def tails(u, rng):
    """B3: do early features separate later large gains from large losses, and do the two differ in timing?"""
    rows, timing = [], []
    for cut, end, rule, large in ((30, 120, "settled", LARGE), (30, 120, "settled", LARGE_ALT), (60, 150, "settled", LARGE),
                                  (30, 120, "official", LARGE)):
        d, _, early, late = window(u, cut, end, rule)
        f, on = features(early, cut)
        y = outcomes(late, large)
        g, l = y["large_gain"], y["large_loss"]
        big = (g + l) > 0
        for scope, base in (("all users", np.ones(len(g), bool)), ("changed early", on.any(1))):
            for fn in ("abs_movement", "largest_change", "n_changes", "gains", "losses", "net_growth", "vtd", "abs_vtd"):
                def three(ix):
                    x, sg = f[fn][ix], d.segment[ix]
                    ok = ~big[ix]
                    ag = auc(x[ok | (g[ix] == 1)], g[ix][ok | (g[ix] == 1)], sg[ok | (g[ix] == 1)])
                    al = auc(x[ok | (l[ix] == 1)], l[ix][ok | (l[ix] == 1)], sg[ok | (l[ix] == 1)])
                    return ag, al, ag - al, auc(x[~ok], g[ix][~ok], sg[~ok])
                ix = np.flatnonzero(base)
                ob = three(ix)
                b = np.array([three(rng.choice(ix, len(ix))) for _ in range(200)])
                q = np.nanquantile(b, [.025, .975], axis=0)
                rows.append({"cutoff": cut, "end": end, "rule": rule, "large": large, "scope": scope, "feature": fn,
                             "gains_n": int(g[base].sum()), "losses_n": int(l[base].sum()),
                             **{k: v for i, nm in enumerate(("auc_gain", "auc_loss", "difference", "auc_gain_vs_loss"))
                                for k, v in ((nm, ob[i]), (nm + "_lo95", q[0, i]), (nm + "_hi95", q[1, i]))}})
    # Sizes and timing of single-interval changes, D7-D120
    d, _, v, _ = window(u, 120, 120, "settled")
    x = np.diff(v, axis=1)
    for s in ["all", *MAIN]:
        z = x[(d.segment == s) | (s == "all")]
        for j in range(x.shape[1]):
            c = z[:, j][np.abs(z[:, j]) > EPS]
            timing.append({"segment": s, "interval": f"D{H[j]}-{H[j + 1]}", "users": len(z), "changes": len(c),
                           "share_positive": (c > 0).mean(), "gains_100": int((c >= 100).sum()), "losses_100": int((c <= -100).sum()),
                           "median_gain": np.median(c[c > 0]), "median_loss": np.median(c[c < 0]),
                           "p99_gain": np.quantile(c[c > 0], .99), "p99_loss": np.quantile(c[c < 0], .01),
                           "net_sum": c.sum()})
    # Do the same users have both a large gain and a large loss? Compared with dealing large-loss flags out
    # among users with the same number of changes.
    k = (np.abs(x) > EPS).sum(1)
    for cut_size in (LARGE, LARGE_ALT):
        hg, hl = (x >= cut_size).any(1), (x <= -cut_size).any(1)
        sim = []
        for _ in range(500):
            z = hl.copy()
            for i in range(2, 9):
                ix = np.flatnonzero(k == i)
                z[ix] = hl[rng.permutation(ix)]
            sim.append((hg & z & (k >= 2)).sum())
        timing.append({"segment": "all", "interval": f"users with both a gain and a loss of {cut_size:.0f}+ (null in medians)",
                       "users": int((hg | hl).sum()), "changes": int((hg & hl).sum()), "gains_100": int(hg.sum()), "losses_100": int(hl.sum()),
                       "median_gain": float(np.quantile(sim, .025)), "median_loss": float(np.quantile(sim, .975)), "net_sum": float(np.mean(sim))})
    # Order of signs in consecutive changes of the same user
    for s in MAIN:
        z = x[d.segment == s]
        cnt = np.zeros((2, 2), int)
        for row in z:
            c = row[np.abs(row) > EPS]
            for a, b in zip(c[:-1], c[1:]):
                cnt[int(a > 0), int(b > 0)] += 1
        timing.append({"segment": s, "interval": "P(gain | last gain) - P(gain | last loss)", "users": len(z), "changes": int(cnt.sum()),
                       "share_positive": cnt[1, 1] / cnt[1].sum() - cnt[0, 1] / cnt[0].sum()})
    return pl.DataFrame(rows), pl.DataFrame(timing, infer_schema_length=None)


def mix(u, rng, reps=500):
    """B5: later differences between segments and cohorts, before and after weighting to one early-feature mix."""
    rows, shares = [], []
    for cut, end, rule in ((30, 120, "settled"), (30, 60, "settled"), (60, 150, "settled"), (30, 120, "official")):
        d, old, early, late = window(u, cut, end, rule)
        f, on = features(early, cut)
        y = outcomes(late)
        k = np.minimum(on.sum(1), 2)
        cell = np.where(k == 0, 0, 2 * k - 1)  # 0; then 1 and 2+ changes, each split by movement at the pooled median
        cell += ((k > 0) & (f["abs_movement"] > np.median(f["abs_movement"][k > 0])))
        C = 5
        onehot = np.eye(C)[cell]
        for yn in ("any_change", "n_changes_later", "net"):
            t = y[yn]

            def means(masks, ref, w):
                out = []
                target = (w[ref] @ onehot[ref]) / w[ref].sum()
                for m in masks:
                    cw = w[m] @ onehot[m]
                    cm = (w[m] * t[m]) @ onehot[m] / np.maximum(cw, 1e-12)
                    out += [(w[m] @ t[m]) / w[m].sum(), (cm * target)[cw > 0].sum() / target[cw > 0].sum()]
                return np.array(out).reshape(-1, 2)

            def run(label, masks, ref, names):
                ob = means(masks, ref, np.ones(len(t)))
                B = np.zeros((reps, *ob.shape))
                for r in range(reps):
                    w = np.zeros(len(t))
                    for m in masks:
                        ix = np.flatnonzero(m)
                        w[ix] = np.bincount(rng.integers(0, len(ix), len(ix)), minlength=len(ix))
                    B[r] = means(masks, ref, w)
                pairs = [(i, j) for i in range(len(masks)) for j in range(i + 1, len(masks))]
                for i, j in pairs:
                    dif, bd = ob[i] - ob[j], B[:, i] - B[:, j]
                    q = np.quantile(bd, [.025, .975], axis=0)
                    cq = np.quantile(np.abs(bd[:, 1]) - np.abs(bd[:, 0]), [.025, .975])
                    rows.append({"cutoff": cut, "end": end, "rule": rule, "outcome": yn, "comparison": label,
                                 "first": names[i], "second": names[j], "first_mean": ob[i, 0], "second_mean": ob[j, 0],
                                 "raw_difference": dif[0], "raw_lo95": q[0, 0], "raw_hi95": q[1, 0],
                                 "reweighted_difference": dif[1], "reweighted_lo95": q[0, 1], "reweighted_hi95": q[1, 1],
                                 "change_in_gap": abs(dif[1]) - abs(dif[0]), "change_lo95": cq[0], "change_hi95": cq[1]})

            seg = [d.segment == s for s in MAIN]
            run("segments", seg, np.ones(len(t), bool), MAIN)
            for s, m in zip(MAIN, seg):
                run(f"cohorts in {s}", [m & old, m & ~old], m, ["older", "newer"])
        for s in MAIN:
            for nm, m in (("all", d.segment == s), ("older", (d.segment == s) & old), ("newer", (d.segment == s) & ~old)):
                sh = onehot[m].mean(0)
                shares.append({"cutoff": cut, "end": end, "rule": rule, "segment": s, "cohort": nm, "n": int(m.sum()),
                               "no_change": sh[0], "one_small": sh[1], "one_large": sh[2], "two_plus_small": sh[3], "two_plus_large": sh[4]})
    return pl.DataFrame(rows), pl.DataFrame(shares)


def main():
    u, rng = load_users(), np.random.default_rng(SEED)
    specs = [(30, 120, "settled", LARGE, "changed"), (30, 120, "settled", LARGE, "all"), (60, 150, "settled", LARGE, "changed"),
             (60, 150, "settled", LARGE, "all"), (30, 120, "settled", LARGE_ALT, "changed"), (30, 120, "official", LARGE, "changed")]
    pl.concat([test_features(u, *s, rng) for s in specs], how="vertical_relaxed").write_csv(OUT / "behaviour_feature_tests.csv")
    pl.concat([grouped(u, 30, 120, "settled", rng), grouped(u, 60, 150, "settled", rng),
               grouped(u, 30, 120, "official", rng)]).write_csv(OUT / "behaviour_groups.csv")
    pl.concat([strata_test(u, 30, 120, rng), strata_test(u, 60, 150, rng)]).write_csv(OUT / "behaviour_persistence.csv")
    a, b = frequency_null(u, rng)
    a.write_csv(OUT / "behaviour_frequency_null.csv")
    b.write_csv(OUT / "behaviour_concentration.csv")
    a, b = tails(u, rng)
    a.write_csv(OUT / "behaviour_tails.csv")
    b.write_csv(OUT / "behaviour_timing.csv")
    a, b = mix(u, rng)
    a.write_csv(OUT / "behaviour_mix.csv")
    b.write_csv(OUT / "behaviour_mix_shares.csv")


if __name__ == "__main__":
    main()
