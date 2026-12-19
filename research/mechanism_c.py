"""Round 8, Agent C: what each growth model assumes, checked against signed change components and composition.

Descriptive and power calculations only. No candidate is scored and no forecast value is produced.
"Official" is days_observed >= h. "Settled" is days_observed >= h + 13.
Run from the project root: uv run python research/mechanism_c.py
"""
import numpy as np
import polars as pl

from common import HORIZONS, ROOT, SEED, SEGMENTS, THRESHOLD, load_c, load_ref

H = np.array(HORIZONS)
J = {h: j for j, h in enumerate(HORIZONS)}
MAIN = SEGMENTS[:4]
LAG, REPS, EPS = 13, 4000, 1e-9
rng = np.random.default_rng(SEED)
df = load_c()
V = df.select([f"vtd_d{h}" for h in HORIZONS]).to_numpy().astype(float)  # NaN where not eligible
SEG, AGE = df["segment"].to_numpy().astype(str), df["days_observed"].to_numpy()


def save(rows, name):
    t = pl.DataFrame(rows, infer_schema_length=None)
    t.write_csv(ROOT / f"results/mechanism_c_{name}.csv", float_precision=5)
    return t


def users(s, h, lag=LAG):
    return np.where(((SEG == s) if s != "pooled" else np.isin(SEG, MAIN)) & (AGE >= h + lag))[0]


def change(k, a, b):
    d = V[k, J[b]] - V[k, J[a]]
    return np.where(np.abs(d) > EPS, d, 0.0)


def boot(stats, reps=REPS):
    """Bootstrap sums; users with all-zero rows share one bin (exact)."""
    n, live = len(stats), stats[(stats != 0).any(1)]
    p = np.r_[np.full(len(live), 1 / n), 1 - len(live) / n]
    return rng.multinomial(n, p / p.sum(), size=reps)[:, :-1] @ live


def ci(x):
    x = np.asarray(x)[np.isfinite(x)]
    return (float(np.quantile(x, .05)), float(np.quantile(x, .95))) if len(x) else (np.nan, np.nan)


def parts(d):
    """Per-user columns whose sums give every component: gain flag, loss flag, gain size, loss size."""
    return np.stack([d > 0, d < 0, np.maximum(d, 0), np.maximum(-d, 0)], -1).astype(float)


def comp(x, n):
    """x[..., 4] sums -> components."""
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b, g, l = (x[..., i] for i in range(4))
        return {"share_changing": (a + b) / n, "gain_frequency": a / n, "loss_frequency": b / n, "gain_share_q": a / (a + b),
                "mean_gain": g / a, "mean_loss": l / b, "net": (g - l) / n, "net_per_changer": (g - l) / (a + b), "gross_per_changer": (g + l) / (a + b)}


SHAPE = {"log": np.log, "sqrt": np.sqrt, "linear": lambda x: np.asarray(x, float)}


# ---------- 1. growth shapes against components, fixed settled cohorts ----------
def rel_shape(name, w):
    f = SHAPE[name]
    r = np.array([f(b) - f(a) for a, b in w])
    return r / r[0]


rows, need, fit = [], [], []
COHORTS = [("aurora", 120), ("aurora", 150), ("aurora", 180), ("dune", 150), ("dune", 180), ("dune", 210), ("borealis", 150), ("cobalt", 150), ("pooled", 150)]
for s, end in COHORTS:
    k = users(s, end)
    w = [(30, 60)] + [(a, a + 30) for a in range(60, end, 30)]
    for drop in (False, True):
        kk = k
        if drop:   # sensitivity: leave out the user who moves D30-to-end growth most
            kk = np.delete(k, np.abs(change(k, 30, end) - change(k, 30, end).mean()).argmax())
        n = len(kk)
        P = np.stack([parts(change(kk, a, b)) for a, b in w], 1)
        B = boot(P.reshape(n, -1)).reshape(REPS, len(w), 4)
        est, bs = comp(P.sum(0), n), comp(B, n)
        for q in est:
            for i, (a, b) in enumerate(w):
                lo, hi = ci(bs[q][:, i])
                with np.errstate(divide="ignore", invalid="ignore"):
                    rlo, rhi = ci(bs[q][:, i] / bs[q][:, 0])
                rows.append(dict(segment=s, cohort_end=end, without_top_user=drop, n=n, window=f"D{a}-D{b}", quantity=q, value=est[q][i], lo90=lo, hi90=hi,
                                 relative_to_first=est[q][i] / est[q][0], rel_lo90=rlo, rel_hi90=rhi, log=rel_shape("log", w)[i], sqrt=rel_shape("sqrt", w)[i], linear=1.0))
        # what value per changer, gain share and gain size would have to be for each shape, with frequency as observed
        for name in SHAPE:
            r = rel_shape(name, w)
            for i, (a, b) in enumerate(w[1:], 1):
                p, mp, ml, q = (est[x][i] for x in ("share_changing", "mean_gain", "mean_loss", "gain_share_q"))
                target = est["net"][0] * r[i]
                vs = bs["net"][:, i] - bs["net"][:, 0] * r[i]
                lo, hi = ci(vs)
                need.append(dict(segment=s, cohort_end=end, without_top_user=drop, n=n, shape=name, window=f"D{a}-D{b}",
                                 needed_net_per_changer_rel=r[i] / (p / est["share_changing"][0]), seen_net_per_changer_rel=est["net_per_changer"][i] / est["net_per_changer"][0],
                                 needed_mean_gain=(target / p + (1 - q) * ml) / q, seen_mean_gain=mp, needed_gain_share=(target / p + ml) / (mp + ml), seen_gain_share=q,
                                 net_minus_shape=est["net"][i] - target, diff_lo90=lo, diff_hi90=hi))
        # one-level fits to the whole vector of window changes, with bootstrap covariance and a centred-bootstrap p value
        for early in (False, True):
            ww = ([(7, 30)] if early else []) + w
            G = np.stack([change(kk, a, b) for a, b in ww], 1)
            g, gb = G.mean(0), boot(G) / n
            W = np.linalg.inv(np.cov(gb.T))
            late = np.array([float(a >= 60) for a, _ in ww])
            first = np.eye(len(ww))[:, late == 0]
            X = {"flat": np.zeros((len(ww), 0)), **{m: np.array([[SHAPE[m](b) - SHAPE[m](a)] for a, b in ww], float) for m in SHAPE},
                 "free to D60, steady after": np.c_[first, 30 * late], "free to D60, flat after": first}
            for m, x in X.items():
                hat = x @ np.linalg.pinv(x.T @ W @ x) @ x.T @ W if x.shape[1] else np.zeros((len(ww),) * 2)
                M = np.eye(len(ww)) - hat
                T = lambda y: np.einsum("...i,ij,...j", y @ M.T, W, y @ M.T)
                fit.append(dict(segment=s, cohort_end=end, without_top_user=drop, n=n, includes_D7_D30=early, shape=m, free_parameters=x.shape[1], windows=len(ww),
                                misfit=float(T(g)), p_value=float((T(gb - g) >= T(g)).mean())))
# power of the same fit test: if one shape (fitted to the data) were true, how often would another be rejected at 5%?
power = []
for s, end in (("aurora", 150), ("dune", 150), ("dune", 210), ("pooled", 150)):
    for early in (False, True):
        k = users(s, end); ww = ([(7, 30)] if early else []) + [(30, 60)] + [(a, a + 30) for a in range(60, end, 30)]
        G = np.stack([change(k, a, b) for a, b in ww], 1); g = G.mean(0); C = np.cov((boot(G) / len(k)).T); W = np.linalg.inv(C)
        late = np.array([float(a >= 60) for a, _ in ww]); first = np.eye(len(ww))[:, late == 0]
        X = {**{m: np.array([[SHAPE[m](b) - SHAPE[m](a)] for a, b in ww], float) for m in SHAPE}, "free to D60, steady after": np.c_[first, 30 * late]}
        hat = {m: x @ np.linalg.pinv(x.T @ W @ x) @ x.T @ W for m, x in X.items()}
        Z = rng.multivariate_normal(np.zeros(len(ww)), C, 20000)
        for truth in X:
            for tested in X:
                if tested != truth:
                    M = np.eye(len(ww)) - hat[tested]; T = lambda y: np.einsum("...i,ij,...j", y @ M.T, W, y @ M.T)
                    power.append(dict(segment=s, cohort_end=end, n=len(k), includes_D7_D30=early, true_shape=truth, tested_shape=tested, power_at_5pct=float((T(Z + hat[truth] @ g) > np.quantile(T(Z), .95)).mean())))
save(power, "shape_power")
shapes, needed, fits = save(rows, "log_components"), save(need, "shape_requirements"), save(fit, "shape_fit")

# ---------- 2. how far apart the shapes are past today's support, and users needed ----------
Z2 = (1.6449 + .8416) ** 2   # one-sided 5%, 80% power
rows = []
for s in ("aurora", "dune"):
    n_off = np.array([(users(s, h, 0)).size for h in H])
    base = int(H[(n_off >= THRESHOLD).sum() - 1])
    chain = lambda a, b: sum(change(users(s, H[i + 1], 0), H[i], H[i + 1]).mean() for i in range(J[a], J[b]))
    total, after = chain(7, base), chain(60, base)
    grow = {m: (lambda h, m=m: total * (SHAPE[m](h) - SHAPE[m](base)) / (SHAPE[m](base) - SHAPE[m](7))) for m in SHAPE}
    grow["early burst, then steady"] = lambda h: after / (base - 60) * (h - base)
    grow["flat"] = lambda h: 0.0
    # spread of one user's change over 30 days: latest windows with 500 settled users
    ends = [e for e in (120, 150, 180, 210) if users(s, e).size >= THRESHOLD]
    for h in (210, 240, 270) if s == "aurora" else (240, 270, 300, 330):
        L = h - base
        e = ends[-1]
        a = max([x for x in H if x <= e - min(L, 90)])
        d = change(users(s, e), int(a), e)
        sd = d.std(ddof=1) * np.sqrt(L / (e - a))
        sdt = np.delete(d, np.abs(d - d.mean()).argmax()).std(ddof=1) * np.sqrt(L / (e - a))
        # same length of window among users settled at D120, where aurora's largest winner (Case 1) is present
        d2 = change(users(s, 120), {30: 90, 60: 60, 90: 30}[min(L, 90)], 120); sd2 = d2.std(ddof=1) * np.sqrt(L / min(L, 90))
        gr = {m: float(f(h)) for m, f in grow.items()}
        for x, y in (("early burst, then steady", "log"), ("linear", "log"), ("sqrt", "log"), ("log", "flat"), ("early burst, then steady", "flat")):
            gap = gr[x] - gr[y]
            rows.append(dict(segment=s, base=base, n_base_official=int(n_off[J[base]]), horizon=h, shape_1=x, shape_2=y, growth_1=gr[x], growth_2=gr[y], gap=gap, sd_user_change=sd, sd_from=f"D{a}-D{e}",
                             users_needed=Z2 * sd ** 2 / gap ** 2, sd_without_top=sdt, users_needed_without_top=Z2 * sdt ** 2 / gap ** 2, sd_settled_D120=sd2, users_needed_sd_D120=Z2 * sd2 ** 2 / gap ** 2,
                             chained_growth_D7_base=total, chained_growth_D60_base=after))
separation = save(rows, "shape_separation")

# ---------- 3. component scorecard ----------
rows = []
auc = lambda x, y: np.nan if y.all() or not y.any() else float((rank(x)[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum()))


def rank(x):
    _, inv, c = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(c) - (c - 1) / 2)[inv]


def spearman(x, y):
    return float(np.corrcoef(rank(x), rank(y))[0, 1])


KEY = {"p": "share_changing", "q": "gain_share_q", "m+": "mean_gain", "m-": "mean_loss"}


def add(c, question, where, value, lo=None, hi=None, n=None, note=""):
    rows.append(dict(component=c, question=question, where=where, value=value, lo90=lo, hi90=hi, n=n, note=note))


seg_est = {}
for s in MAIN:
    k = users(s, 120)
    P = parts(change(k, 90, 120)); b = comp(boot(P), len(k)); e = comp(P.sum(0), len(k))
    for c, q in KEY.items():
        add(c, "relative standard error, D90-D120", s, float(np.nanstd(b[q]) / e[q]), n=len(k))
    P = parts(change(k, 30, 120)); seg_est[s] = (comp(P.sum(0), len(k)), comp(boot(P), len(k)), len(k))
    # older against newer arrivals at the same ages
    old, new = users(s, 120), np.setdiff1d(users(s, 60), users(s, 120))
    x, y = (parts(change(u, 30, 60)) for u in (old, new))
    ex, ey, bx, by = comp(x.sum(0), len(old)), comp(y.sum(0), len(new)), comp(boot(x), len(old)), comp(boot(y), len(new))
    for c, q in KEY.items():
        add(c, "newer / older arrivals, D30-D60", s, float(ey[q] / ex[q]), *ci(by[q] / bx[q]), n=len(new))
    for c, side in (("m+", 1), ("m-", -1)):
        d = np.sort(np.maximum(side * change(k, 30, 120), 0))[::-1]
        add(c, "share of total held by top 1 user, D30-D120", s, float(d[0] / d.sum()), n=int((d > 0).sum()))
        add(c, "share of total held by top 5 users, D30-D120", s, float(d[:5].sum() / d.sum()), n=int((d > 0).sum()))
for c, q in KEY.items():      # segments: homogeneity
    e = np.array([seg_est[s][0][q] for s in MAIN]); v = np.array([np.nanvar(seg_est[s][1][q]) for s in MAIN])
    w = 1 / v; m = (w * e).sum() / w.sum(); Q = float((w * (e - m) ** 2).sum())
    add(c, "highest / lowest segment, D30-D120", "four segments", float(e.max() / e.min()), n=sum(seg_est[s][2] for s in MAIN), note=f"homogeneity chi-square {Q:.2f} on 3, normal p {float((rng.chisquare(3, 200000) >= Q).mean()):.3f}")
k = users("pooled", 150)
W2 = [(30, 60), (120, 150)]
P = np.stack([parts(change(k, a, b)) for a, b in W2], 1)
e, b = comp(P.sum(0), len(k)), comp(boot(P.reshape(len(k), -1)).reshape(REPS, 2, 4), len(k))
for c, q in KEY.items():
    add(c, "D120-D150 / D30-D60, same users", "pooled", float(e[q][1] / e[q][0]), *ci(b[q][:, 1] / b[q][:, 0]), n=len(k))
k = users("pooled", 120)
path = np.stack([change(k, H[i], H[i + 1]) for i in range(J[30])], 1)
count, net0, move = (path != 0).sum(1), path.sum(1), np.abs(path).sum(1)
d = change(k, 30, 120); hit = d != 0
R = 400
for c, u, fx in (("p", np.arange(len(k)), lambda i: auc(count[i], hit[i])), ("q", np.where(hit)[0], lambda i: auc(net0[i], d[i] > 0)),
                 ("m+", np.where(d > 0)[0], lambda i: spearman(move[i], d[i])), ("m-", np.where(d < 0)[0], lambda i: spearman(move[i], -d[i]))):
    bs = [fx(rng.choice(u, len(u))) for _ in range(R)]
    add(c, "predictable at D30", "pooled", fx(u), *ci(bs), n=len(u), note={"p": "AUC of changed-interval count", "q": "AUC of early net change"}.get(c, "rank correlation with early movement"))
bs = [np.corrcoef(move[i], d[i])[0, 1] ** 2 for i in (rng.integers(0, len(k), len(k)) for _ in range(R))]
add("net change", "predictable at D30", "pooled", float(np.corrcoef(move, d)[0, 1] ** 2), *ci(bs), n=len(k), note="R-squared of early movement")
components = save(rows, "components")

# ---------- 4. composition identity ----------
rows, curves = [], []
for s in SEGMENTS:
    for rule, lag in (("official", 0), ("settled", LAG)):
        size = np.array([users(s, h, lag).size for h in H])
        floor = THRESHOLD if size[0] >= THRESHOLD else 100
        last = int((size >= floor).sum()) - 1
        if last < 1:
            continue
        tot = np.zeros(2); allu = users(s, 7, lag); n0 = len(allu)
        elig = np.stack([AGE[allu] >= h + lag for h in H[:last + 1]], 1)
        x = np.where(elig, np.nan_to_num(V[allu, :last + 1]), 0.0)
        st = np.c_[elig, x, np.where(elig[:, 1:], x[:, :-1], 0)]            # counts, sums, sums at t of those reaching t2
        C = rng.multinomial(n0, np.full(n0, 1 / n0), size=800).astype(float) @ st
        for which, z in (("est", st.sum(0)[None]), ("boot", C)):
            c, sm, prev = z[:, :last + 1], z[:, last + 1:2 * last + 2], z[:, 2 * last + 2:]
            m = sm / c; within = (sm[:, 1:] - prev) / c[:, 1:]; who = prev / c[:, 1:] - m[:, :-1]
            if which == "est":
                M, Wn, Wh = m[0], within[0], who[0]
            else:
                bw, bh = within, who
        assert np.allclose(np.diff(M), Wn + Wh)
        for i in list(range(last)) + ["total", "D30 to last"]:
            sel = slice(i, i + 1) if isinstance(i, int) else slice(0 if i == "total" else J[30], last)
            a, b = (H[i], H[i + 1]) if isinstance(i, int) else (H[sel.start], H[last])
            if a >= b:
                continue
            r = dict(segment=s, rule=rule, start=int(a), end=int(b), step=isinstance(i, int), supported=floor == THRESHOLD, n_start=int(size[J[a]]), n_end=int(size[J[b]]),
                     mean_change=float(M[J[b]] - M[J[a]]), within=float(Wn[sel].sum()), who_counted=float(Wh[sel].sum()))
            r["within_lo90"], r["within_hi90"] = ci(bw[:, sel].sum(1)); r["who_lo90"], r["who_hi90"] = ci(bh[:, sel].sum(1))
            if isinstance(i, int) and rule == "official":
                u = users(s, b, 0); un = u[AGE[u] < b + LAG]; se = u[AGE[u] >= b + LAG]
                r |= dict(n_unsettled=len(un), within_unsettled=float(change(un, a, b).mean()) if len(un) else None, within_settled=float(change(se, a, b).mean()) if len(se) else None)
            rows.append(r)
        # fitted growth: the curve as published against same-user steps
        if floor == THRESHOLD:
            chain = np.r_[M[0], M[0] + np.cumsum(Wn)]
            for first in (7, 30):
                j = np.arange(J[first], last + 1)
                for name in ("log", "linear"):
                    x = SHAPE[name](H[j].astype(float))
                    full = np.polyfit(x, M[j], 1)[0]; same = np.polyfit(x, chain[j], 1)[0]
                    Mb = np.c_[C[:, last + 1:2 * last + 2] / C[:, :last + 1]]
                    cb = np.c_[Mb[:, 0], Mb[:, :1] + np.cumsum(bw, 1)]
                    xx = (x - x.mean()) / ((x - x.mean()) ** 2).sum()
                    diff = (Mb[:, j] - cb[:, j]) @ xx
                    curves.append(dict(segment=s, rule=rule, fitted_from=first, fitted_to=int(H[last]), shape=name, unit="VTD per ln(day)" if name == "log" else "VTD per 30 days", slope_published_curve=full * (30 if name == "linear" else 1),
                                       slope_same_user_steps=same * (30 if name == "linear" else 1), diff_lo90=ci(diff)[0] * (30 if name == "linear" else 1), diff_hi90=ci(diff)[1] * (30 if name == "linear" else 1)))
composition, fitted = save(rows, "composition"), save(curves, "fitted_growth")

# ---------- 5. worked example, no noise: what a fitted log slope means ----------
rows = []
ages = np.arange(7, 241)                     # one arrival a day
hs = H[:J[210] + 1]
for label, start_gap, grow_gap, k0, lag in (("A no user grows, older users start 10 higher", 10, 0, 0, 0), ("B every user grows 5 ln(h/7), same start", 0, 0, 5, 0), ("C as B, older users start 10 higher", 10, 0, 5, 0),
                                            ("D as B, values stop 13 days early", 0, 0, 5, 13), ("E older users grow twice as fast, same start", 0, 5, 5, 0)):
    old = (ages - ages.min()) / (ages.max() - ages.min())
    val = lambda a, h: 5 + start_gap * old[ages >= a] + (k0 + grow_gap * old[ages >= a]) * np.log(np.maximum(np.minimum(h, ages[ages >= a] - lag), 7) / 7)
    m = np.array([val(h, h).mean() for h in hs]); step = np.array([(val(b, b) - val(b, a)).mean() for a, b in zip(hs[:-1], hs[1:])])
    x = np.log(hs)
    rows.append(dict(case=label, newest_user_slope=k0, all_user_slope=k0 + grow_gap / 2, slope_published_curve=np.polyfit(x, m, 1)[0], slope_same_user_steps=np.polyfit(x, m[0] + np.r_[0, np.cumsum(step)], 1)[0],
                     mean_D210=m[-1], newest_user_D210=5 + k0 * np.log(30)))
example = save(rows, "worked_example")

# ---------- 6. one growth mechanism, several levels? ----------
rows = []
CRIT, NCP = 7.815, 10.90      # chi-square, 3 df: 5% critical value and noncentrality for 80% power


def homogeneity(label, e, v, names):
    w = 1 / np.array(v); e = np.array(e); m = (w * e).sum() / w.sum(); Q = float((w * (e - m) ** 2).sum())
    tau2 = max(0, (Q - 3) / (w.sum() - (w ** 2).sum() / w.sum()))
    p = float((rng.chisquare(3, 200000) >= Q).mean())
    for s, x, vv, ww in zip(names, e, v, w):
        rows.append(dict(quantity=label, segment=s, value=x, se=np.sqrt(vv), common_value=m, chi_square=Q, p_normal=p, between_segment_sd=np.sqrt(tau2), detectable_if_only_this_one_differs=float(np.sqrt(NCP / (ww * (1 - ww / w.sum()))))))


for drop in (False, True):
    tag = ", without each top user" if drop else ""
    for a, b in ((30, 120), (60, 120), (30, 150)):
        e, v = [], []
        for s in MAIN:
            d = change(users(s, b), a, b)
            d = np.delete(d, np.abs(d - d.mean()).argmax()) if drop else d
            e.append(d.mean()); v.append(d.var(ddof=1) / len(d))
        homogeneity(f"net change D{a}-D{b}{tag}", e, v, MAIN)
        if not drop:
            homogeneity(f"net change D{a}-D{b}, clipped at 100", *zip(*[((lambda c: (c.mean(), c.var(ddof=1) / len(c)))(np.clip(change(users(s, b), a, b), -100, 100))) for s in MAIN]), MAIN)
e, v = [], []
for s in MAIN:
    k = users(s, 150); P = np.stack([parts(change(k, *w)) for w in W2], 1)
    b = comp(boot(P.reshape(len(k), -1)).reshape(REPS, 2, 4), len(k))["share_changing"]; x = comp(P.sum(0), len(k))["share_changing"]
    e.append(np.log(x[1] / x[0])); v.append(np.var(np.log(b[:, 1] / b[:, 0])))
homogeneity("log fall in share changing, D30-D60 to D120-D150", e, v, MAIN)
common = save(rows, "common_growth")


# is ordinary (clipped) growth the same in every segment? label permutation, all ages and one shared arrival period
def spread(x, lab):
    m = np.array([x[lab == i].mean() for i in range(4)]); v = np.array([x[lab == i].var(ddof=1) / (lab == i).sum() for i in range(4)]); w = 1 / v
    return float((w * (m - (w * m).sum() / w.sum()) ** 2).sum()), m


rows = []
for end in (120, 150):
    k = users("pooled", end)
    for tag, u in (("all settled", k), ("up to 200 days observed", k[AGE[k] <= 200])):
        lab = np.array([MAIN.index(i) for i in SEG[u]])
        for cut in (50, 100, 200, 1000, np.inf):
            x = np.clip(change(u, 30, end), -cut, cut); Q, m = spread(x, lab)
            nul = np.array([spread(x, rng.permutation(lab))[0] for _ in range(1000)])
            rows.append(dict(window=f"D30-D{end}", users=tag, clipped_at=float(cut), n=len(u), smallest_segment=int(np.bincount(lab).min()), **dict(zip(MAIN, map(float, m))), p_permutation=float((1 + (nul >= Q).sum()) / 1001)))
body = save(rows, "body_growth")

# ---------- 7. claims of agents A and B, recomputed ----------
rows = []


def claim(who, text, quantity, value, lo=None, hi=None, n=None):
    rows.append(dict(agent=who, claim=text, quantity=quantity, value=value, lo90=lo, hi90=hi, n=n))


k = users("pooled", 120)
for tag, x in (("raw", V[k, J[120]]), ("clipped at 100", np.clip(V[k, J[120]], -100, 100))):
    f = lambda lab: sum((lab == s).sum() * (x[lab == s].mean() - x.mean()) ** 2 for s in MAIN) / ((x - x.mean()) ** 2).sum()
    nul = [f(rng.permutation(SEG[k])) for _ in range(1000)]
    claim("A", "segment explains 0.13% of D120 variation", f"eta-squared, {tag}", float(f(SEG[k])), n=len(k))
    claim("A", "segment explains 0.13% of D120 variation", f"same with shuffled labels, {tag}", float(np.mean(nul)), *ci(nul), n=len(k))
ref = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in load_ref().filter(pl.col("supported")).to_dicts()}
for s in ("aurora", "dune"):
    for end in (120, 150, 180) + ((210,) if s == "dune" else ()):
        for m in "AB":
            if (m, s, end) in ref:
                claim("A", "aurora grows like B, dune like A", f"{s} D30-D{end}: Market {m}", ref[(m, s, end)] - ref[(m, s, 30)])
        for rule, lag in (("settled", LAG), ("official", 0)):
            d = change(users(s, end, lag), 30, end)
            dt = np.delete(d, np.abs(d - d.mean()).argmax())
            claim("A", "aurora grows like B, dune like A", f"{s} D30-D{end}: C {rule}", d.mean(), *ci(boot(d[:, None])[:, 0] / len(d)), n=len(d))
            claim("A", "aurora grows like B, dune like A", f"{s} D30-D{end}: C {rule}, without top user", dt.mean(), *ci(boot(dt[:, None])[:, 0] / len(dt)), n=len(dt))
idle = {}
for s in ("aurora", "dune"):
    for tag, u in (("all settled", users(s, 120)), ("133-200 days", users(s, 120)[AGE[users(s, 120)] <= 200])):
        z = np.all(np.abs(np.diff(V[u, :J[120] + 1], axis=1)) <= EPS, 1).astype(float)
        idle[s, tag] = z
for tag in ("all settled", "133-200 days"):
    x, y = idle["dune", tag], idle["aurora", tag]
    se = np.sqrt(x.var() / len(x) + y.var() / len(y)); g = x.mean() - y.mean()
    claim("A", "dune's extra idleness disappears at matched arrival", f"dune minus aurora, {tag}", g, g - 1.645 * se, g + 1.645 * se, n=len(x))
for s, end in (("aurora", 120), ("aurora", 150), ("aurora", 180), ("dune", 150), ("dune", 180), ("dune", 210)):
    for drop in (0, 1, 3, 5):
        for a0 in (30, 60):
            k = users(s, end); d = change(k, end - 30, end) - change(k, a0, a0 + 30)
            if a0 + 30 > end - 30:
                continue
            if drop:
                d = np.delete(d, np.argsort(-np.abs(d - d.mean()))[:drop])
            claim("B", "net growth slows in aurora, less consistently in dune", f"{s} to D{end}: last window minus D{a0}-D{a0 + 30}, {drop} users left out", d.mean(), *ci(boot(d[:, None])[:, 0] / len(d)), n=len(d))
k = users("pooled", 150)
d1, d2 = change(k, 30, 60), change(k, 120, 150)
both = (d1 != 0) & (d2 != 0)
L1, L2 = (np.log(np.abs(np.where(d == 0, 1, d))) for d in (d1, d2))
claim("B", "typical size of change rises; perhaps only larger users remain", "all changers, log size, last minus first", L2[d2 != 0].mean() - L1[d1 != 0].mean(), n=len(k))
x = (L2 - L1)[both]; claim("B", "typical size of change rises; perhaps only larger users remain", "same users changing in both windows", x.mean(), *ci(boot(x[:, None])[:, 0] / len(x)), n=len(x))
claim("B", "typical size of change rises; perhaps only larger users remain", "first-window log size: changed in both minus changed only then", L1[both].mean() - L1[(d1 != 0) & ~both].mean(), n=int((d1 != 0).sum()))
q = lambda d: (d > 0).sum() / (d != 0).sum()
bb = boot(np.stack([d1 > 0, d1 != 0, d2 > 0, d2 != 0], 1).astype(float))
claim("B", "losses become rarer too", "gain share of changes, last minus first", q(d2) - q(d1), *ci(bb[:, 2] / bb[:, 3] - bb[:, 0] / bb[:, 1]), n=len(k))
for s in MAIN:
    k = users(s, 150); P = np.stack([parts(change(k, *w)) for w in W2], 1); b = comp(boot(P.reshape(len(k), -1)).reshape(REPS, 2, 4), len(k))["share_changing"]; x = comp(P.sum(0), len(k))["share_changing"]
    claim("B", "share changing falls in every segment", s, x[1] - x[0], *ci(b[:, 1] - b[:, 0]), n=len(k))
for s, a, b in (("aurora", 60, 150), ("aurora", 60, 120), ("dune", 60, 210), ("dune", 60, 180), ("dune", 60, 150)):
    d = change(users(s, b), a, b); claim("lead", "growth after D60 in a fixed settled cohort", f"{s} D{a}-D{b}", d.mean(), *ci(boot(d[:, None])[:, 0] / len(d)), n=len(d))
for s in MAIN:      # share of the last official step's days that can't have been recorded yet
    h = int(H[(np.array([users(s, x, 0).size for x in H]) >= THRESHOLD).sum() - 1]); a = AGE[users(s, h, 0)]
    claim("lead", "lag", f"{s}: share of days in the 30 before D{h} not yet recorded", float(np.maximum(0, LAG - (a - h)).mean() / 30), n=len(a))
claims = save(rows, "claims")

if __name__ == "__main__":
    pl.Config.set_tbl_rows(400); pl.Config.set_tbl_cols(40); pl.Config.set_tbl_width_chars(260); pl.Config.set_fmt_str_lengths(90); pl.Config.set_float_precision(3); pl.Config.set_tbl_hide_dataframe_shape(True); pl.Config.set_tbl_hide_column_data_types(True)
    print(shapes.filter(~pl.col("without_top_user") & pl.col("segment").is_in(["aurora", "dune"]) & pl.col("cohort_end").is_in([150, 210])).drop("without_top_user"))
    print(needed.filter(pl.col("segment").is_in(["aurora", "dune"]) & pl.col("cohort_end").is_in([150, 210])))
    print(fits.pivot(on="shape", index=["segment", "cohort_end", "without_top_user", "n", "includes_D7_D30"], values="p_value"))
    for t in (separation, components, body, composition.filter(~pl.col("step")), fitted, example, common, claims):
        print(t)
