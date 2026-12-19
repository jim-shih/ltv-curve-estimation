"""Mechanism round, part A: what the acquisition segments are and why they differ. Descriptive and retrospective; no forecast is fitted.

settled  = days_observed >= h + 13. Groups use values up to D30 only. A "change" is a net VTD change between two horizons.
Run from the project root: uv run python research/mechanism_a.py   (seeded, under 60 s)
"""
import numpy as np
import polars as pl

from common import HORIZONS, ROOT, SEED, SEGMENTS, load_ref
from validation import MAIN, load_users

H = np.array(HORIZONS)
IX = {h: i for i, h in enumerate(HORIZONS)}
LAG, CLIP, EPS = 13, 100.0, 1e-9
PERMS, REPS = 9999, 2000
BAND = (133, 200)  # every settled-D120 aurora user is inside it, so all four main segments overlap there
OUT = ROOT / "results"


def rng(k):
    return np.random.default_rng([SEED, k])


def save(rows, name, cols=None):
    f = pl.DataFrame(rows, schema=cols, orient="row" if cols else None, infer_schema_length=None)
    f.with_columns(pl.col(pl.Float64).round(5)).write_csv(OUT / f"mechanism_a_{name}.csv")
    return f


def boot(n, g, reps=REPS):
    return g.multinomial(n, np.full(n, 1 / n), reps).astype(np.float64)


def ci(a):
    return np.nanquantile(a, [.05, .95])


def settled(u, h, lo=0, hi=10**9):
    return u.take((u.observed >= h + LAG) & (u.observed >= lo) & (u.observed <= hi))


def steps(v, a, b):
    """Interval changes between horizons a and b."""
    d = np.diff(v[:, IX[a]: IX[b] + 1], axis=1)
    return np.where(np.abs(d) > EPS, d, 0.0)


# 1. Profile -------------------------------------------------------------------------------------
def profile(u):
    """One row per cohort, segment and metric, with a 90% user-bootstrap interval where the metric is a mean or share."""
    rows, g = [], rng(1)
    for h in (30, 60, 120):
        for label, lo, hi in (("settled", 0, 10**9), ("settled, 133-200 days observed", *BAND)):
            if label != "settled" and h != 120:
                continue
            d = settled(u, h, lo, hi)
            for s in SEGMENTS:
                m = d.segment == s
                n = int(m.sum())
                if n < 5:
                    continue
                v, age = d.value[m], d.observed[m]
                st, y, y7 = steps(v, 7, h), v[:, IX[h]], v[:, 0]
                net, move, cnt = y - y7, np.abs(st).sum(1), (st != 0).sum(1)
                gains, losses = np.clip(st, 0, None).sum(1), -np.clip(st, None, 0).sum(1)
                last = np.where(st != 0, H[1: IX[h] + 1], 7).max(1)
                W = boot(n, g) / n
                add = lambda k, x, b=(None, None): rows.append((label, h, s, n, k, float(x), *b))
                mean = lambda k, x: add(k, np.mean(x), map(float, ci(W @ np.asarray(x, float))))
                for q in (10, 50, 90):
                    add(f"days_observed_p{q}", np.quantile(age, q / 100))
                for nm, x in (("D7", y7), (f"D{h}", y)):
                    for q in (10, 25, 50, 75, 90):
                        add(f"vtd_{nm}_p{q}", np.quantile(x, q / 100))
                    mean(f"share_zero_{nm}", x == 0)
                    mean(f"share_negative_{nm}", x < 0)
                    mean(f"mean_vtd_{nm}", x)
                    mean(f"clipped_mean_vtd_{nm}", np.clip(x, -CLIP, CLIP))
                mean("share_no_change_after_D7", cnt == 0)
                for k in (1, 2):
                    mean(f"share_{k}_changed_intervals", cnt == k)
                mean("share_3plus_changed_intervals", cnt >= 3)
                mean("share_changed_in_last_interval", st[:, -1] != 0)
                if (cnt > 0).any():
                    add("changers_median_last_change_horizon", np.median(last[cnt > 0]))
                    add("changers_median_movement", np.median(move[cnt > 0]))
                mean("mean_movement_D7_to_h", move)
                mean("mean_net_D7_to_h", net)
                mean("mean_gains", gains)
                mean("mean_losses", losses)
                mean("share_users_gain_100plus", net >= 100)
                mean("share_users_loss_100plus", net <= -100)
                o = np.sort(move)[::-1]
                if o.sum() > 0:
                    add("movement_share_top_1pct", o[: max(1, round(.01 * n))].sum() / o.sum())
                    add("movement_share_top_user", o[0] / o.sum())
                i = np.argmax(np.abs(y - y.mean()))
                add("mean_vtd_without_top_user", np.delete(y, i).mean())
                add("top_user_effect_on_mean", y.mean() - np.delete(y, i).mean())
                add("top_user_variance_share", (y[i] - y.mean()) ** 2 / ((y - y.mean()) ** 2).sum())
    save(rows, "profile", ["cohort", "horizon", "segment", "n", "metric", "value", "lo90", "hi90"])


def cohorts(u):
    """Same age window (D30-D60), by how long ago the user arrived."""
    rows, g, d = [], rng(2), settled(u, 60)
    for s in SEGMENTS:
        for lo, hi in ((73, 132), (133, 200), (201, 10**9)):
            m = (d.segment == s) & (d.observed >= lo) & (d.observed <= hi)
            n = int(m.sum())
            if n < 5:
                continue
            v, W = d.value[m], boot(int(m.sum()), g) / m.sum()
            net = v[:, IX[60]] - v[:, IX[30]]
            for k, x in (("share_changed_D7_D30", (steps(v, 7, 30) != 0).any(1)), ("share_changed_D30_D60", (steps(v, 30, 60) != 0).any(1)),
                         ("clipped_mean_vtd_D60", np.clip(v[:, IX[60]], -CLIP, CLIP)), ("mean_vtd_D60", v[:, IX[60]]), ("mean_net_D30_D60", net)):
                rows.append((s, f"{lo}-{hi}" if hi < 10**9 else f"{lo}+", n, k, float(np.mean(x)), *map(float, ci(W @ x.astype(float)))))
    save(rows, "cohorts", ["segment", "days_observed", "n", "metric", "value", "lo90", "hi90"])


def maturity(u):
    """The same quantities with maturity ignored, under the official rule, settled, and settled with matched arrival dates.
    'ignored' reads each user's latest recorded value whatever their age: a value today, not a D120 outcome."""
    rows, g = [], rng(3)
    for s in MAIN:
        for rule, m in (("ignored", (u.observed >= 7)), ("official D120", u.observed >= 120), ("settled D120", u.observed >= 133),
                        ("settled D120, 133-200 days", (u.observed >= BAND[0]) & (u.observed <= BAND[1]))):
            m = m & (u.segment == s)
            v = u.value[m]
            y = v[:, IX[120]]  # for immature users this column holds the latest value carried forward
            c = (steps(v, 7, 120) != 0)
            W = boot(len(v), g) / len(v)
            for k, x in (("mean_vtd", y), ("clipped_mean_vtd", np.clip(y, -CLIP, CLIP)), ("share_no_change_after_D7", ~c.any(1)), ("mean_changed_intervals", c.sum(1))):
                rows.append((s, rule, len(v), float(np.median(u.observed[m])), k, float(np.mean(x)), *map(float, ci(W @ x.astype(float)))))
    save(rows, "maturity", ["segment", "rule", "n", "median_days_observed", "metric", "value", "lo90", "hi90"])


# 2. Are the differences distinguishable from noise? ----------------------------------------------
STATS = [("share changing", "body"), ("share above pooled median VTD", "body"), ("clipped mean VTD", "body"), ("clipped mean change", "body"),
         ("share VTD below zero", "body"), ("share moving 100+", "tail"), ("share VTD beyond 100", "tail"), ("raw mean VTD", "tail"), ("raw mean change", "tail")]


def stat_columns(d, a, h):
    y, x = d.value[:, IX[h]], d.value[:, IX[a]]
    net = y - x
    return np.column_stack([(steps(d.value, a, h) != 0).any(1), y > np.median(y), np.clip(y, -CLIP, CLIP), np.clip(net, -CLIP, CLIP),
                            y < 0, np.abs(net) >= 100, np.abs(y) >= 100, y, net]).astype(float)


def tstat(sa, sa2, na, tot, tot2, nb):
    """Welch t for every column from sums and sums of squares of group a."""
    ma, mb = sa / na, (tot - sa) / nb
    se = np.sqrt(np.maximum(sa2 / na - ma**2, 0) / na + np.maximum((tot2 - sa2) / nb - mb**2, 0) / nb)
    return ma - mb, np.maximum(se, 1e-12)


def holm(p):
    p, o = np.asarray(p), np.argsort(p)
    out = np.empty(len(p))
    out[o] = np.minimum(1, np.maximum.accumulate(p[o] * (len(p) - np.arange(len(p)))))
    return out


def permutation(u):
    """Pairwise label permutation with a studentised difference. Holm over all 162 tests (3 windows x 6 pairs x 9 statistics).
    detectable_* = additive gap found in 80% of samples drawn from the pooled pair; too small for tail-driven gaps."""
    rows = []
    k = 0
    for cohort, lo, hi, windows in (("settled", 0, 10**9, ((7, 30), (30, 60), (30, 120))), ("settled, 133-200 days observed", *BAND, ((30, 120),))):
        for a, h in windows:
            d = settled(u, h, lo, hi)
            for i in range(4):
                for j in range(i + 1, 4):
                    k += 1
                    g = rng(100 + k)
                    e = d.take((d.segment == MAIN[i]) | (d.segment == MAIN[j]))
                    X = stat_columns(e, a, h)
                    lab = e.segment == MAIN[i]
                    na, nb = int(lab.sum()), int((~lab).sum())
                    X0 = X - X.mean(0)
                    Z = np.column_stack([X0, X0**2]).astype(np.float64)
                    tot, q = Z.sum(0), len(STATS)
                    diff, se = tstat((lab @ Z)[:q], (lab @ Z)[q:], na, tot[:q], tot[q:], nb)
                    t0, T = diff / se, np.empty((PERMS, q))
                    for b in range(0, PERMS, 1111):
                        r = min(1111, PERMS - b)
                        S = g.permuted(np.broadcast_to(lab.astype(np.float64), (r, len(lab))), axis=1) @ Z
                        x1, x2 = tstat(S[:, :q], S[:, q:], na, tot[:q], tot[q:], nb)
                        T[b: b + r] = x1 / x2
                    p = (1 + (np.abs(T) >= np.abs(t0) - 1e-12).sum(0)) / (PERMS + 1)
                    n = na + nb
                    A = g.multinomial(na, np.full(n, 1 / n), 1000) @ Z
                    B = g.multinomial(nb, np.full(n, 1 / n), 1000) @ Z
                    dd, ss = tstat(A[:, :q], A[:, q:], na, A[:, :q] + B[:, :q], A[:, q:] + B[:, q:], nb)
                    need = []
                    for level in (.05, .05 / 54):
                        c = np.quantile(np.abs(T), 1 - level, axis=0)
                        need.append(np.maximum(np.quantile(c * ss - dd, .8, axis=0), np.quantile(c * ss + dd, .8, axis=0)))
                    keep = np.ones(n, bool)
                    for side in (lab, ~lab):
                        f = np.flatnonzero(side)
                        keep[f[np.argmax(np.abs(X0[f, 8 if h != 30 else 7]))]] = False
                    trimmed = X[lab & keep].mean(0) - X[~lab & keep].mean(0)
                    for z, (nm, part) in enumerate(STATS):
                        rows.append({"cohort": cohort, "window": f"D{a}-D{h}", "first": MAIN[i], "second": MAIN[j], "n_first": na, "n_second": nb,
                                     "part": part, "statistic": nm, "first_value": X[lab, z].mean(), "second_value": X[~lab, z].mean(), "gap": diff[z],
                                     "gap_without_each_top_user": trimmed[z], "p": p[z], "detectable_one_test": need[0][z], "detectable_corrected": need[1][z]})
    f = pl.DataFrame(rows, infer_schema_length=None)
    main = (f["cohort"] == "settled").to_numpy()
    adj = np.empty(len(f))
    for m in (main, ~main):  # the matched-arrival rerun is its own family of 54
        adj[m] = holm(f["p"].to_numpy()[m])
    f = f.with_columns(p_holm=pl.Series(adj))
    save(f.to_dicts(), "permutation")


def early_groups(v):
    """Three groupings from values up to D30. Cut-offs are pooled, not within segment: within-segment thirds would make the mix equal by construction."""
    st, x = steps(v, 7, 30), v[:, IX[30]]
    cnt, move = (st != 0).sum(1), np.abs(st).sum(1)
    q = np.quantile(move[cnt > 0], [1 / 3, 2 / 3])
    big = np.quantile(np.abs(x), .75)
    return {"change count": cnt, "movement thirds": np.where(cnt == 0, 0, 1 + np.searchsorted(q, move)),
            "D30 value (alternative)": np.select([x <= -big, x < 0, x < big], [0, 1, 2], 3)}


def conditional_test(u):
    """H1 against H2: shuffle segment labels among all users, then only inside early groups, then inside group x arrival band."""
    rows, d = [], settled(u, 120)
    d = d.take(np.isin(d.segment, MAIN))
    X, seg = stat_columns(d, 30, 120), np.array([MAIN.index(s) for s in d.segment])
    use = [0, 3, 5, 8]
    X = X[:, use]
    G = early_groups(d.value)
    band = np.digitize(d.observed, [167, 201])
    strata = {"none": np.zeros(len(seg), int), "change count": G["change count"], "movement thirds": G["movement thirds"], "D30 value (alternative)": G["D30 value (alternative)"],
              "arrival band": band, "change count x arrival band": G["change count"] * 3 + band}
    L = np.eye(4)[seg]
    n_s = L.sum(0)
    for k, (nm, c) in enumerate(strata.items()):
        g = rng(300 + k)
        _, c = np.unique(c, return_inverse=True)
        E = np.eye(c.max() + 1)[c]
        R = X - (E @ ((E.T @ X) / E.sum(0)[:, None]))  # value minus its stratum mean
        sd = R.std(0)
        order = np.argsort(c, kind="stable")
        stat = lambda S: ((S / n_s[:, None] / sd) ** 2 * n_s[:, None]).sum(-2)
        obs, dev = stat(L.T @ R), (L.T @ R) / n_s[:, None]
        hits = np.zeros(len(use))
        reps = 2999
        for _ in range(reps):
            p = np.empty(len(seg), int)
            p[order] = np.argsort(c + g.random(len(c)) * .999)
            s = seg[p]
            S = np.stack([np.bincount(s, R[:, z], 4) for z in range(len(use))], 1)
            hits += stat(S) >= obs - 1e-12
        for z, w in enumerate(use):
            rows.append({"shuffled_within": nm, "statistic": STATS[w][0], "n": len(seg), "strata": int(c.max() + 1), "chi_square_like": obs[z], "p": (1 + hits[z]) / (reps + 1),
                         **{f"{s}_minus_expected": dev[i, z] for i, s in enumerate(MAIN)}})
    # how much of the spread between users the label accounts for
    y = d.value[:, IX[120]]
    for nm, t in (("raw VTD D120", y), ("clipped VTD D120", np.clip(y, -CLIP, CLIP)), ("changed D30-D120", X[:, 0])):
        b = sum(n_s[i] * (t[seg == i].mean() - t.mean()) ** 2 for i in range(4)) / ((t - t.mean()) ** 2).sum()
        rows.append({"shuffled_within": "variance share", "statistic": nm, "n": len(seg), "strata": 1, "chi_square_like": b, "p": None, **{f"{s}_minus_expected": None for s in MAIN}})
    save(rows, "conditional")


# 3. Mix against within-group value ----------------------------------------------------------------
def split(N, Y):
    """N, Y: reps x segments x groups (users, outcome sums). Exact symmetric split of each segment's gap to the pooled mean."""
    P = N / N.sum(-1, keepdims=True)
    M = np.divide(Y, N, out=np.full(Y.shape, np.nan), where=N > 0)
    N0, Y0 = N.sum(-2, keepdims=True), Y.sum(-2, keepdims=True)
    P0, M0 = N0 / N0.sum(-1, keepdims=True), Y0 / np.maximum(N0, 1)
    M = np.where(np.isnan(M), M0, M)  # an empty cell adds nothing to the within-group term
    mix, within = ((P - P0) * (M + M0) / 2).sum(-1), ((M - M0) * (P + P0) / 2).sum(-1)
    return (P * M).sum(-1) - (P0 * M0).sum(-1), mix, within, (P0 * M).sum(-1)


def decomposition(u):
    rows, cells = [], []
    k = 0
    for sample, h, lo, hi, drop in (("all", 120, 0, 10**9, 0), ("without each segment's top user", 120, 0, 10**9, 1), ("without each segment's top 5", 120, 0, 10**9, 5),
                                    ("133-200 days observed", 120, *BAND, 0), ("all", 60, 0, 10**9, 0)):
        d = settled(u, h, lo, hi)
        d = d.take(np.isin(d.segment, MAIN))
        grp = early_groups(d.value)  # fixed before anyone is set aside
        net, y = d.value[:, IX[h]] - d.value[:, IX[30]], d.value[:, IX[h]]
        outs = {"share changing": (steps(d.value, 30, h) != 0).any(1).astype(float), "mean net change": net, "mean VTD": y,
                "net change, clipped at 100": np.clip(net, -CLIP, CLIP), "net change, part beyond 100": net - np.clip(net, -CLIP, CLIP),
                "VTD, clipped at 100": np.clip(y, -CLIP, CLIP), "VTD, part beyond 100": y - np.clip(y, -CLIP, CLIP)}
        W = {}
        for s in MAIN:
            f = np.flatnonzero(d.segment == s)
            W[s] = (f, np.vstack([np.ones(len(f)), boot(len(f), rng(500 + k))]))
            k += 1
        for gn, c in grp.items():
            C = int(c.max()) + 1
            for on, t in outs.items():
                N, Y, size = np.zeros((REPS + 1, 4, C)), np.zeros((REPS + 1, 4, C)), []
                for i, s in enumerate(MAIN):
                    f, w = W[s]
                    if drop and on != "share changing":
                        base = net if "change" in on else y
                        top = np.argsort(-np.abs(base[f] - base[f].mean()))[:drop]
                        w = w.copy()
                        w[:, top] = 0
                    e = np.eye(C)[c[f]]
                    N[:, i], Y[:, i] = w @ e, w @ (e * t[f][:, None])
                    size.append(N[0, i].min())
                gap, mix, within, std = split(N, Y)
                assert np.abs(gap - mix - within).max() < 1e-6
                for i, s in enumerate(MAIN):
                    rows.append({"sample": sample, "window": f"D30-D{h}", "grouping": gn, "outcome": on, "segment": s, "n": int(N[0, i].sum()), "smallest_group_n": int(size[i]),
                                 "segment_mean": Y[0, i].sum() / N[0, i].sum(), "pooled_mean": Y[0].sum() / N[0].sum(), "standardised_mean": std[0, i],
                                 **{f"{nm}{x}": v for nm, a in (("gap", gap), ("mix", mix), ("within", within)) for x, v in zip(("", "_lo90", "_hi90"), (a[0, i], *ci(a[1:, i])))}})
                    if sample == "all" and h == 120 and on in ("share changing", "mean net change", "mean VTD"):
                        for q in range(C):
                            nq = int(N[0, i, q])
                            b = Y[1:, i, q] / np.maximum(N[1:, i, q], 1)
                            cells.append((gn, on, s, q, nq, nq / N[0, i].sum(), Y[0, i, q] / max(nq, 1), *map(float, ci(b))))
    save(rows, "decomposition")
    save(cells, "group_cells", ["grouping", "outcome", "segment", "group", "n", "share_of_segment", "mean", "lo90", "hi90"])


def weights(u):
    """Segment shares under three user populations, and the weighted D120 mean each would give. Illustration of the weights a market figure needs; not an estimate of it."""
    pops = {"all supplied users": u.observed >= 0, "arrived in the last 60 days": u.observed < 60, "mature at D120": u.observed >= 120}
    mu = [u.value[(u.segment == s) & pops["mature at D120"], IX[120]].mean() for s in MAIN]
    rows = []
    for nm, m in pops.items():
        n = np.array([(m & (u.segment == s)).sum() for s in SEGMENTS])
        w = n[:4] / n[:4].sum()
        rows.append({"population": nm, "n": int(n.sum()), **{f"share_{s}": k / n.sum() for s, k in zip(SEGMENTS, n)}, "four_segment_weighted_official_D120_mean": float(w @ mu)})
    save(rows, "weights")


# 4. What A and B can show -------------------------------------------------------------------------
def transfer(u):
    """Supported A/B cells only, beside Market C settled means for the same step."""
    ref, rows, g = load_ref(), [], rng(700)
    for s in SEGMENTS:
        for mk in ("A", "B"):
            r = ref.filter((pl.col("market") == mk) & (pl.col("segment") == s)).sort("horizon_days")
            ok = dict(zip(r["horizon_days"], r["supported"]))
            v, n = dict(zip(r["horizon_days"], r["vtd"])), dict(zip(r["horizon_days"], r["ftd_count"]))
            if not ok.get(30):
                continue
            hs = [h for h in HORIZONS if ok[h]]
            row = {"segment": s, "market": mk, "last_supported": hs[-1], "users_D7": n[7], "users_left_D120": n[120] / n[7] if ok[120] else None,
                   "flat_steps": sum(v[b] <= v[a] + 1e-9 for a, b in zip(hs, hs[1:])), "steps": len(hs) - 1}
            for a, b in ((0, 7), (0, 30), (30, 120)):
                nm = f"D{b}" if a == 0 else f"growth_D{a}_D{b}"
                row[f"ref_{nm}"] = v[b] - (v[a] if a else 0) if ok[b] else None
                m = (u.segment == s) & (u.observed >= b + LAG)
                x = u.value[m][:, IX[b]] - (u.value[m][:, IX[a]] if a else 0)
                l = ci(boot(len(x), g) @ x / len(x)) if len(x) >= 30 else (None, None)
                m = (u.segment == s) & (u.observed >= b)
                off = u.value[m][:, IX[b]] - (u.value[m][:, IX[a]] if a else 0)
                row |= {f"C_{nm}_n": len(x), f"C_{nm}": x.mean(), f"C_{nm}_lo90": l[0], f"C_{nm}_hi90": l[1],
                        f"C_{nm}_without_top_user": np.delete(x, np.argmax(np.abs(x - x.mean()))).mean(), f"C_{nm}_official": off.mean()}
            row["C_users_left_D120_official"] = ((u.segment == s) & (u.observed >= 120)).sum() / ((u.segment == s) & (u.observed >= 7)).sum()
            rows.append(row)
    save(rows, "transfer")


if __name__ == "__main__":
    u = load_users()
    for f in (profile, cohorts, maturity, permutation, conditional_test, decomposition, weights, transfer):
        f(u)
