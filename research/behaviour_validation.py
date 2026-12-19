"""Independent checks of the behavioural feature and estimator findings (B1-B5). Retrospective: all data was already inspected.
Own code throughout; no function from the checked scripts is used. Run: uv run python research/behaviour_validation.py
"""
import time
from pathlib import Path

import numpy as np
import polars as pl
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261219
H = [7, 14, 20, 30, 40, 50, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360]
J = {h: i for i, h in enumerate(H)}
MAIN = ["aurora", "borealis", "cobalt", "dune"]
raw = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
SEG = np.array([s.removeprefix("segment_") for s in raw["segment"].to_list()])
AGE = raw["days_observed"].to_numpy()
VAL = raw.select([f"vtd_d{h}" for h in H]).to_numpy().astype(float)


def rng(k):
    return np.random.default_rng([SEED, 77, k])


def feats(V, cut):
    """Loop-free features from columns D7..cut. V may be the full table: later columns are not read."""
    c = J[cut]
    d = V[:, 1:c + 1] - V[:, :c]
    d = np.where(np.abs(d) > 1e-9, d, 0)
    on = d != 0
    move = np.abs(d).sum(1)
    big = np.abs(d).max(1)
    last = np.array([max([H[j + 1] for j in range(c) if r[j]], default=7) for r in on])
    rev = np.array([sum(a * b < 0 for a, b in zip(z[:-1], z[1:])) for z in (r[r != 0] for r in np.sign(d))], float)
    mid = 20 if cut == 30 else 30
    k = J[mid]
    slow = np.abs(d[:, :k]).sum(1) / (mid - 7) - np.abs(d[:, k:]).sum(1) / (cut - mid)
    return {"n_changes": on.sum(1).astype(float), "recency": last.astype(float), "abs_movement": move, "largest_change": big,
            "concentration": np.where(move > 0, big / np.where(move > 0, move, 1), 1.), "sign_reversal": rev, "slowing_movement": slow,
            "vtd": V[:, c], "abs_vtd": np.abs(V[:, c])}


def outs(V, start, end):
    d = np.diff(V[:, J[start]:J[end] + 1], axis=1)
    d = np.where(np.abs(d) > 1e-9, d, 0)
    net = V[:, J[end]] - V[:, J[start]]
    moved = (d != 0).any(1)
    return {"n_changes_later": (d != 0).sum(1).astype(float), "movement": np.abs(d).sum(1), "net": net,
            "size_if_moved": np.where(moved, np.abs(d).sum(1), np.nan), "gain_if_moved": np.where(moved & (np.abs(net) > 1e-9), net > 0, np.nan).astype(float)}


def halves(seg, age):
    old = np.zeros(len(seg), bool)
    for s in MAIN:
        m = seg == s
        old[m] = age[m] > np.median(age[m])
    return old


def prho(x, y, ctrl, seg):
    """Pooled within-segment partial rank correlation."""
    a, b = [], []
    for s in np.unique(seg):
        m = seg == s
        Z = np.column_stack([np.ones(m.sum())] + [rankdata(c[m]) / m.sum() for c in ctrl])
        Q = [rankdata(t[m]) / m.sum() for t in (x, y)]
        ra, rb = (q - Z @ np.linalg.lstsq(Z, q, rcond=None)[0] for q in Q)
        a.append(ra), b.append(rb)
    a, b = np.concatenate(a), np.concatenate(b)
    d = np.sqrt((a @ a) * (b @ b))
    return a @ b / d if d > 0 else np.nan


def effects():
    """a, b, c: features from the raw file, by segment and cohort, after corruption, after removing large users, and with a gap."""
    rows, leak = [], []
    for cut, end, lag in ((30, 120, 13), (60, 150, 13), (30, 120, 0)):
        keep = np.isin(SEG, MAIN) & (AGE >= end + lag)
        V, seg, old = VAL[keep], SEG[keep], halves(SEG[keep], AGE[keep])
        f = feats(V, cut)
        bad = V.copy()
        bad[:, J[cut] + 1:] = rng(1).normal(0, 1e6, bad[:, J[cut] + 1:].shape)
        g = feats(bad, cut)
        for k in f:
            leak.append((cut, end, lag, k, bool(np.array_equal(f[k], g[k]))))
        y = outs(V, cut, end)
        gap = outs(V, H[J[cut] + 1], end)     # skips the first interval, so no shared boundary value
        ch = f["n_changes"] > 0
        rule = "settled" if lag else "official"
        for fn in ("n_changes", "recency", "abs_movement", "largest_change", "concentration", "sign_reversal", "slowing_movement", "abs_vtd"):
            for yn in y:
                t = y[yn]
                ok = ch & np.isfinite(t) & ((f["n_changes"] >= 2) if fn in ("concentration", "sign_reversal") else True)
                C = [f[k] for k in ("vtd", "abs_vtd") if k != fn] + ([f["n_changes"]] if fn in ("concentration", "sign_reversal") else [])

                def go(m, tt=t):
                    return prho(f[fn][m], tt[m], [c[m] for c in C], seg[m]) if m.sum() > 30 else np.nan
                order = np.argsort(-np.where(ok, np.abs(y["net"]), -1))
                no = lambda q: ok & ~np.isin(np.arange(len(ok)), order[:q])
                g2 = gap[yn]
                r = {"cutoff": cut, "end": end, "rule": rule, "feature": fn, "outcome": yn, "n": int(ok.sum()), "rho": go(ok), "older": go(ok & old), "newer": go(ok & ~old),
                     **{f"{s}_{c}": go(ok & (seg == s) & o) for s in MAIN for c, o in (("older", old), ("newer", ~old))},
                     "without_10_largest_movers": go(no(10)), "without_100_largest_movers": go(no(100)), "outcome_after_gap": go(ch & np.isfinite(g2) & ok, g2)}
                if cut == 30 and lag and fn in ("n_changes", "abs_movement") and yn in ("n_changes_later", "movement", "net"):
                    ix, b = np.flatnonzero(ok), []
                    R = rng(2)
                    for _ in range(200):     # users resampled and re-ranked every time
                        i = R.choice(ix, len(ix))
                        b.append(prho(f[fn][i], t[i], [c[i] for c in C], seg[i]))
                    r |= {"lo95": float(np.quantile(b, .025)), "hi95": float(np.quantile(b, .975))}
                rows.append(r)
    return pl.DataFrame(rows, infer_schema_length=None), pl.DataFrame(leak, orient="row", schema=["cutoff", "end", "lag", "feature", "unchanged_after_corruption"])


def contrasts(f, seg):
    """Group pairs (a minus b). Thirds are set within segment among early changers."""
    n, third = f["n_changes"], np.zeros(len(seg), int)
    for s in np.unique(seg):
        m = (seg == s) & (n > 0)
        third[m] = 1 + (rankdata(f["abs_movement"][m], "ordinal") - 1) * 3 // m.sum()
    return {"highest third by movement minus other changers": (third == 3, (third == 1) | (third == 2)),
            "2+ changes minus 1": (n >= 2, n == 1), "any early change minus none": (n > 0, n == 0)}


def means():
    """b, c and g: mean net gaps, what extremes do to them, and the smallest gap found 80% of the time."""
    rows, R = [], rng(3)
    for cut, end in ((30, 120), (60, 150)):
        keep = np.isin(SEG, MAIN) & (AGE >= end + 13)
        V, seg = VAL[keep], SEG[keep]
        old, f = halves(seg, AGE[keep]), feats(V, cut)
        net = V[:, J[end]] - V[:, J[cut]]
        for name, (A, B) in contrasts(f, seg).items():
            for s in ["all", *MAIN]:
                for co, o in (("all", np.ones(len(seg), bool)), ("older", old), ("newer", ~old)):
                    m = o & ((seg == s) | (s == "all"))
                    a, b = net[m & A], net[m & B]
                    if min(len(a), len(b)) < 15:
                        continue
                    def sim(z):
                        c = z - z.mean()
                        x = c[R.integers(0, len(c), (1500, len(c)))]
                        return x.mean(1), x.var(1) / (len(c) - 1)
                    (ma, va), (mb, vb) = sim(a), sim(b)
                    d, se, obs = ma - mb, np.sqrt(va + vb), a.mean() - b.mean()
                    pw = lambda g: float((np.abs(d + g) > 1.96 * se).mean())
                    grid = np.linspace(0, 12 * d.std(), 600)
                    crit = np.quantile(np.abs(d / se), .95)      # cutoff that gives a true 5% error rate in these tails
                    size = lambda sign: next((g for g in grid if (np.abs(d + sign * g) > crit * se).mean() >= .8), np.nan)
                    up = next((g for g in grid if pw(g) >= .8), np.nan)
                    dn = next((g for g in grid if pw(-g) >= .8), np.nan)
                    both, ia = np.r_[a, b], np.r_[np.ones(len(a), bool), np.zeros(len(b), bool)]
                    cut10 = np.argsort(-np.abs(both))[10:]
                    k1 = np.argsort(-np.abs(both))[1:]
                    dr = lambda k: both[k][ia[k]].mean() - both[k][~ia[k]].mean()
                    rows.append((cut, end, name, s, co, len(a), len(b), obs, obs + np.quantile(d, .025), obs + np.quantile(d, .975), dr(k1), dr(cut10), net[m].mean(), pw(0.), up, dn, pw(obs), size(1), size(-1), float((np.abs(d + obs) > crit * se).mean())))
    return pl.DataFrame(rows, orient="row", schema=["cutoff", "end", "contrast", "segment", "cohort", "n_a", "n_b", "gap", "lo95", "hi95", "gap_without_top1", "gap_without_top10",
                        "mean_net_all", "false_positive_rate", "smallest_gain_found_80pct", "smallest_loss_found_80pct", "power_at_observed_gap",
                        "smallest_gain_calibrated", "smallest_loss_calibrated", "power_calibrated"])


def groups_from(x, train, name):
    """Group codes with edges taken from training users only."""
    if name in ("split", "count"):
        return np.minimum(x, 1 if name == "split" else 3).astype(int)
    if name == "movement":
        return np.where(x > 0, 1 + np.searchsorted(np.quantile(x[train & (x > 0)], [1 / 3, 2 / 3]), x), 0)
    return np.searchsorted(np.quantile(x[train], [.2, .4, .6, .8]), x)


def out_of_sample():
    """f: train on older users, score newer ones. Grouped means only.
    'time order' trains only on users whose outcome had settled before the scored users' outcomes began to be needed (30 days earlier)."""
    rows, R = [], rng(4)
    for design, cut, end in (("median age split", 30, 120), ("time order", 30, 60), ("median age split", 60, 150)):
        keep = np.isin(SEG, MAIN) & (AGE >= end + 13)
        V, seg, age = VAL[keep], SEG[keep], AGE[keep]
        old = halves(seg, age) if design != "time order" else age >= end + 13 + 30
        f, o = feats(V, cut), outs(V, cut, end)
        X = {"split": f["n_changes"], "VTD fifths": f["vtd"], "absolute VTD fifths": f["abs_vtd"], "count": f["n_changes"], "movement": f["abs_movement"]}
        Y = {"log movement": np.log1p(o["movement"]), "movement": o["movement"], "any change": (o["n_changes_later"] > 0).astype(float), "net": o["net"]}
        for loso in (False, True):
            pred = {(m, y): np.full(len(seg), np.nan) for m in ["constant", *X] for y in Y}
            for s in MAIN:
                te = (seg == s) & ~old
                tr = old & ((seg != s) if loso else (seg == s))
                for y, t in Y.items():
                    pred["constant", y][te] = t[tr].mean()
                    for m, x in X.items():
                        g = groups_from(x, tr, m)
                        for k in np.unique(g[te]):
                            z = t[tr & (g == k)]
                            pred[m, y][te & (g == k)] = z.mean() if len(z) >= 5 else t[tr].mean()
            for s in ["all", *MAIN]:
                te = ~old & ((seg == s) | (s == "all"))
                W = R.multinomial(te.sum(), np.full(te.sum(), 1 / te.sum()), 1000).astype(float)
                for y, t in Y.items():
                    e = {m: (t[te] - pred[m, y][te]) ** 2 for m in ["constant", *X]}
                    skill = {m: 1 - e[m].sum() / e["constant"].sum() for m in e}
                    bs = {m: 1 - (W @ e[m]) / (W @ e["constant"]) for m in e}
                    top = np.argsort(-np.abs(t[te] - t[te].mean()))[1:]
                    for m in X:
                        r = {"design": design, "leave_segment_out": loso, "cutoff": cut, "end": end, "segment": s, "outcome": y, "rule": m, "n_test": int(te.sum()), "skill_vs_constant": skill[m],
                             "lo95": np.quantile(bs[m], .025), "hi95": np.quantile(bs[m], .975), "skill_without_top_user": 1 - e[m][top].sum() / e["constant"][top].sum(),
                             "actual_mean": t[te].mean(), "predicted_mean": pred[m, y][te].mean(), "constant_mean": pred["constant", y][te].mean()}
                        for ref in ("split", "VTD fifths", "absolute VTD fifths"):
                            d = bs[m] - bs[ref]
                            r |= {f"gain_over_{ref}": skill[m] - skill[ref], f"gain_over_{ref}_lo95": np.quantile(d, .025), f"gain_over_{ref}_hi95": np.quantile(d, .975)}
                        rows.append(r)
    return pl.DataFrame(rows, infer_schema_length=None)


def estimand():
    """d: expected value of each estimator when newer users differ in a known way. Real aurora users (D30, D120) are resampled."""
    m = (SEG == "aurora") & (AGE >= 133)
    V = VAL[m]
    X, Y, c = V[:, J[30]], V[:, J[120]], feats(V, 30)["n_changes"] > 0
    R, n, N, reps, rows = rng(5), 800, 2400, 3000, []
    p_mix = np.where(c, .6, 1.)
    for case in ("no difference", "level +10, growth same", "growth -10", "fewer early changers", "fewer early changers, and they grow 30 less"):
        io = R.integers(0, len(X), (reps, n))
        mix = case.startswith("fewer")
        inw = R.choice(len(X), (reps, N - n), p=p_mix / p_mix.sum() if mix else None)
        lx, ly = (10, 10) if case.startswith("level") else (0, -10) if case.startswith("growth") else (0, 0)
        xn, yn, gn, go = X[inw] + lx, Y[inw] + ly, c[inw], c[io]
        if case.endswith("less"):
            yn = yn - 30 * gn
        pop = p_mix / p_mix.sum() if mix else np.full(len(X), 1 / len(X))
        t_new = pop @ (Y - (30 * c if case.endswith("less") else 0)) + ly
        target = (n * Y.mean() + (N - n) * t_new) / N
        x, y = X[io], Y[io]
        xN = (x.sum(1) + xn.sum(1)) / N
        W1 = (go.sum(1) + gn.sum(1)) / N
        y1, y0 = (y * go).sum(1) / go.sum(1), (y * ~go).sum(1) / (~go).sum(1)
        d = y - x
        d1, d0 = (d * go).sum(1) / go.sum(1), (d * ~go).sum(1) / (~go).sum(1)
        w1 = go.mean(1)
        est = {"mature mean": y.mean(1), "own-share strata": w1 * y1 + (1 - w1) * y0, "paired b=1": y.mean(1) + xN - x.mean(1),
               "post-stratified": W1 * y1 + (1 - W1) * y0, "paired and post-stratified": xN + W1 * d1 + (1 - W1) * d0}
        for k, e in est.items():
            rows.append((case, k, Y.mean(), target, e.mean(), e.std() / reps ** .5, e.mean() - Y.mean(), e.mean() - target, float(np.abs(e - est["mature mean"]).max())))
    return pl.DataFrame(rows, orient="row", schema=["cohort_difference", "estimator", "mature_user_mean", "all_user_mean", "estimator_mean", "simulation_se",
                        "minus_mature_user_mean", "minus_all_user_mean", "largest_gap_to_mature_mean"])


def chain(W, V, age, h):
    z = (W @ ((age >= 7) * V[:, 0])) / (W @ (age >= 7).astype(float))
    for j in range(1, J[h] + 1):
        ok = (age >= H[j]).astype(float)
        z = z + (W @ (ok * (V[:, j] - V[:, j - 1]))) / (W @ ok)
    return z


def variance():
    """e and i: variance ratios by formula and bootstrap, official maturity; chain levels and their gap to the official mean."""
    rows, R = [], rng(6)
    for s, h, cuts in (("aurora", 60, (30,)), ("aurora", 90, (30,)), ("aurora", 120, (30,)), ("aurora", 150, (30,)), ("aurora", 180, (30,)), ("borealis", 150, (30, 60)), ("cobalt", 120, (30,)), ("cobalt", 150, (30,)), ("dune", 210, (30,))):
        m = SEG == s
        V, age = VAL[m], AGE[m]
        W = np.vstack([np.ones(len(V)), R.multinomial(len(V), np.full(len(V), 1 / len(V)), 3000)]).astype(float)
        ok = age >= h
        mean = (W @ (ok * V[:, J[h]])) / (W @ ok.astype(float))
        top = np.argmax(np.where(ok, np.abs(V[:, J[h]] - mean[0]), -1))
        top_settled = bool(age[top] >= h + 13)
        ests = {}
        for e in cuts:
            x, y, a = V[:, J[e]], V[:, J[h]], age >= e
            f, sx, sy, cv = 1 - ok.sum() / a.sum(), x[ok].var(), y[ok].var(), np.cov(x[ok], y[ok], bias=True)[0, 1]
            b1 = mean + (W @ (a * x)) / (W @ a.astype(float)) - (W @ (ok * x)) / (W @ ok.astype(float))
            ests[f"paired from D{e}"] = (b1, 1 - f * (2 * cv - sx) / sy, cv / np.sqrt(sx * sy))
        c5 = feats(V, 30)["n_changes"] > 0
        a30 = age >= 30
        ps = 0
        for g in (c5, ~c5):
            ps = ps + (W @ (a30 & g).astype(float)) / (W @ a30.astype(float)) * (W @ ((ok & g) * V[:, J[h]])) / (W @ (ok & g).astype(float))
        ests["post-stratified by D7-D30 split"] = (ps, np.nan, np.nan)
        ests["paired steps from D7"] = (chain(W, V, age, h), np.nan, np.nan)
        for k, (z, form, rho) in ests.items():
            d = z - mean
            rows.append((s, h, k, int(ok.sum()), mean[0], mean[1:].std(), z[0], z[1:].std(), *np.quantile(z[1:], [.05, .95]), (z[1:].std() / mean[1:].std()) ** 2, form, rho, d[0], *np.quantile(d[1:], [.025, .975]), top_settled))
    return pl.DataFrame(rows, orient="row", schema=["segment", "horizon", "estimator", "n", "official_mean", "official_se", "estimate", "se", "lo90", "hi90", "var_ratio_bootstrap", "var_ratio_formula", "correlation",
                        "minus_official", "minus_official_lo95", "minus_official_hi95", "top_user_settled"])


def frequency():
    """Claim 5: does one-step momentum, or fixed differences between users, reproduce the spread AND how long activity is remembered?"""
    rows, R = [], rng(7)
    for s in MAIN:
        V = VAL[(SEG == s) & (AGE >= 133), :J[120] + 1]
        a = np.abs(np.diff(V, axis=1)) > 1e-9
        n, K = a.shape
        p = a.mean(0)
        p1 = [a[a[:, j - 1], j].mean() for j in range(1, K)]
        p0 = [a[~a[:, j - 1], j].mean() for j in range(1, K)]

        def st(z):
            c = np.corrcoef(z.T.astype(float) + 1e-12 * R.random(z.T.shape))
            by = [np.mean([c[i, i + L] for i in range(K - L)]) for L in (1, 4, 7)]
            return np.r_[z.sum(1).var(), by]

        def markov():
            z = R.random((n, K))
            out = np.zeros((n, K), bool)
            out[:, 0] = z[:, 0] < p[0]
            for j in range(1, K):
                out[:, j] = z[:, j] < np.where(out[:, j - 1], p1[j - 1], p0[j - 1])
            return out
        nodes = rng(8).normal(size=4000)

        def probs(sig):      # interval levels matched to the observed shares
            lo, hi = np.full(K, -30.), np.full(K, 30.)
            for _ in range(40):
                mid = (lo + hi) / 2
                q = (1 / (1 + np.exp(-(mid + sig * nodes[:, None])))).mean(0)
                lo, hi = np.where(q < p, mid, lo), np.where(q < p, hi, mid)
            return lo
        lo, hi = 0., 12.
        for _ in range(16):  # spread chosen to match the observed variance in number of changes
            sig = (lo + hi) / 2
            q = 1 / (1 + np.exp(-(probs(sig) + sig * nodes[:, None])))
            lo, hi = (sig, hi) if q.sum(1).var() + (q * (1 - q)).sum(1).mean() < a.sum(1).var() else (lo, sig)
        lev = probs(sig)
        sims = {"independent": lambda: R.random((n, K)) < p, "one-step momentum": markov,
                "fixed user levels": lambda: R.random((n, K)) < 1 / (1 + np.exp(-(lev + sig * R.normal(size=(n, 1)))))}
        ob = st(a)
        for k, g in sims.items():
            z = np.array([st(g()) for _ in range(200)])
            for i, nm in enumerate(("variance of number of changes", "correlation, 1 step apart", "correlation, 4 steps apart", "correlation, 7 steps apart")):
                rows.append((s, n, k, nm, ob[i], z[:, i].mean(), *np.quantile(z[:, i], [.025, .975])))
    return pl.DataFrame(rows, orient="row", schema=["segment", "n", "model", "statistic", "observed", "model_mean", "model_lo95", "model_hi95"])


def statuses():
    """j: statuses rebuilt from the written rules, compared with results/recommendation.csv."""
    t = pl.read_csv(ROOT / "results/recommendation.csv", infer_schema_length=None)
    ref = pl.read_parquet(ROOT / "data/markets_ab_reference_curves.parquet").filter((pl.col("value_type") == "observed") & (pl.col("ftd_count") >= 500))
    R = {(a, s.removeprefix("segment_"), h): v for a, s, h, v in ref.select("market", "segment", "horizon_days", "vtd").iter_rows()}
    lead, out = {"aurora": 100, "dune": 120}, []
    for r in t.iter_rows(named=True):
        s, h = r["segment"], r["horizon"]
        v = VAL[(SEG == s) & (AGE >= h), J[h]]
        flips = len(v) > 1 and np.delete(v, np.abs(v - v.mean()).argmax()).mean() * v.mean() < 0
        n_all = [((SEG == s) & (AGE >= x)).sum() for x in H]
        sup = [x for x, k in zip(H, n_all) if k >= 500]
        ref_here = any((m, s, h) in R for m in "AB")
        if len(v) >= 500:
            want = "Observed, one user sets the sign" if flips else "Observed"
        elif s in lead:
            L, b = h - sup[-1], sup[-1]
            growth = any((m, s, h) in R and (m, s, b) in R for m in "AB")
            want = "Planning estimate" if L <= lead[s] and ("A", s, h) in R and ("A", s, b) in R else "Scenario range" if L <= lead[s] or growth else "Unavailable"
        elif not sup and len(v) >= 100 and len(v) >= .95 * (SEG == s).sum() and not flips:
            want = "Observed, low support"
        elif (s, h) == ("fjord", 360) or max(n_all) < 100:
            want = "Unavailable"
        else:
            want = "Scenario range" if ref_here or (sup and len(v) >= 100) else "Unavailable"
        val = None
        if want == "Observed":
            val = v.mean()
        elif want == "Planning estimate":
            z = VAL[(SEG == s) & (AGE >= b)]
            val = z[:, J[b]].mean() + (z[:, J[b]] - z[:, 0]).mean() * np.log(h / b) / np.log(b / 7)
        same = (val is None) == (r["recommended"] is None) and (val is None or abs(val - r["recommended"]) < 1e-3)
        out.append((s, h, r["status"], want, r["status"] == want, same, r["range_low"], r["range_high"], None if r["range_low"] is None else r["range_high"] - r["range_low"],
                    None if r["range_low"] is None or not len(v) else bool(r["range_low"] - 1e-3 <= v.mean() <= r["range_high"] + 1e-3)))
    return pl.DataFrame(out, orient="row", infer_schema_length=None, schema=["segment", "horizon", "status", "status_rebuilt", "status_matches", "value_matches", "range_low", "range_high", "width", "official_mean_in_range"])


def extras():
    """Spot checks: direction by early change count in older and newer users, concentration of later movement, and cohort activity gaps."""
    rows, R = [], rng(9)
    keep = np.isin(SEG, MAIN) & (AGE >= 133)
    V, seg, age = VAL[keep], SEG[keep], AGE[keep]
    old, f, o = halves(seg, age), feats(V, 30), outs(V, 30, 120)
    g = o["gain_if_moved"]
    for co, m in (("all", np.ones(len(g), bool)), ("older", old), ("newer", ~old)):
        for k in range(4):
            q = m & (f["n_changes"] == k) & np.isfinite(g)
            rows.append(("share gaining, of those who move", co, f"{k} early changes", int(q.sum()), g[q].mean(), None, None))
        for s in MAIN:
            q = m & (seg == s) & np.isfinite(g)
            lo, hi = (q & (f["n_changes"] == 0)), (q & (f["n_changes"] >= 2))
            d = [R.choice(g[hi], hi.sum()).mean() - R.choice(g[lo], lo.sum()).mean() for _ in range(1000)]
            rows.append(("share gaining, 2+ early changes minus none", co, s, int(lo.sum() + hi.sum()), g[hi].mean() - g[lo].mean(), *np.quantile(d, [.025, .975])))
    A, _ = contrasts(f, seg)["highest third by movement minus other changers"]
    rows.append(("highest third", "all", "share of users", len(g), A.mean(), None, None))
    rows.append(("highest third", "all", "share of later movement", len(g), o["movement"][A].sum() / o["movement"].sum(), None, None))
    for nm, b in (("large gains held", o["net"] >= 100), ("large losses held", o["net"] <= -100)):
        rows.append(("highest third", "all", nm, int(b.sum()), (b & A).sum(), None, None))
    # Activity D30-D60 among users who changed by D30: settled at D60 but not D120, minus settled at D120.
    for s in MAIN:
        m = (SEG == s) & (AGE >= 73)
        V, age = VAL[m], AGE[m]
        c, act = feats(V, 30)["n_changes"] > 0, outs(V, 30, 60)["n_changes_later"] > 0
        a, b = act[c & (age < 133)], act[c & (age >= 133)]
        if min(len(a), len(b)) < 20:
            continue
        d = [R.choice(a, len(a)).mean() - R.choice(b, len(b)).mean() for _ in range(1000)]
        rows.append(("activity D30-D60 if changed early", "newer minus older", s, len(a) + len(b), a.mean() - b.mean(), *np.quantile(d, [.025, .975])))
    return pl.DataFrame(rows, orient="row", infer_schema_length=None, schema=["check", "cohort", "group", "n", "value", "lo95", "hi95"])


if __name__ == "__main__":
    t0 = time.time()
    e, l = effects()
    out = {"effects": e, "leakage": l}
    for k, f in (("mean_gaps_power", means), ("out_of_sample", out_of_sample), ("estimand", estimand), ("variance", variance), ("frequency", frequency), ("statuses", statuses), ("extras", extras)):
        out[k] = f()
        print(k, round(time.time() - t0, 1))
    for k, d in out.items():
        d.write_csv(ROOT / f"results/validation_{k}.csv", float_precision=4)
