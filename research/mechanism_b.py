"""Round 8, Agent B: user trajectories, extreme values and the signed decomposition of value growth.

Descriptive and retrospective. Fits no forecasting model and scores no candidate.
"Eligible" is days_observed >= h (official). "Settled" is days_observed >= h + 13.
Run from the project root: uv run python research/mechanism_b.py
"""
import numpy as np
import polars as pl

from common import HORIZONS, ROOT, SEED, SEGMENTS, THRESHOLD, load_c

H = np.array(HORIZONS)
MAIN = SEGMENTS[:4]
LAG, REPS, EPS = 13, 1000, 1e-9
EXTREME = 5000.0  # established boundary for an extreme VTD level
BIG = 1000.0      # established boundary for a large change or level
D30 = HORIZONS.index(30)
OUT = ROOT / "results"
rng = np.random.default_rng(SEED)

df = load_c()
V = df.select([f"vtd_d{h}" for h in HORIZONS]).to_numpy().astype(float)  # NaN where not eligible
SEG, UID, AGE = df["segment"].to_numpy().astype(str), df["user_id"].to_numpy(), df["days_observed"].to_numpy()
J = {h: j for j, h in enumerate(HORIZONS)}


def save(rows, name):
    t = pl.DataFrame(rows, infer_schema_length=None)
    t.write_csv(OUT / f"mechanism_b_{name}.csv", float_precision=6)
    return t


def ci(x):
    x = x[np.isfinite(x)]
    return np.quantile(x, [0.05, 0.95]) if len(x) else np.array([np.nan, np.nan])


def wilson(k, n, z=1.645):
    if n == 0:
        return np.nan, np.nan
    p, d = k / n, 1 + z * z / n
    c, w = p + z * z / (2 * n), z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - w) / d, (c + w) / d


def clean(d):
    return np.where(np.abs(d) > EPS, d, 0.0)


def boot(stats):
    """Bootstrap sums of per-user statistics. Users whose rows are all zero are pooled into one bin (exact)."""
    n, live = len(stats), stats[(stats != 0).any(1)]
    p = np.r_[np.full(len(live), 1 / n), 1 - len(live) / n]
    return rng.multinomial(n, p / p.sum(), size=REPS)[:, :-1] @ live


# ---------- 1. case selection ----------
extreme = np.where((np.abs(np.nan_to_num(V)) > EXTREME).any(1))[0]
top, influence = {}, []
for s in SEGMENTS:
    for j, h in enumerate(HORIZONS):
        k = np.where((SEG == s) & ~np.isnan(V[:, j]))[0]
        if len(k) >= THRESHOLD:
            x = V[k, j]
            t = np.abs(x.mean() - (x.sum() - x) / (len(x) - 1)).argmax()
            top.setdefault(k[t], []).append(f"{s} D{h}")
assert len(extreme) == 8 and sum(map(len, top.values())) == 43
other = [i for i in top if i not in extreme]
order = sorted(extreme, key=lambda i: (SEG[i], AGE[i])) + sorted(other, key=lambda i: (SEG[i], AGE[i]))
CASE = {i: f"Case {k + 1}" for k, i in enumerate(order)}

cases, traj, detect = [], [], []
for i in order:
    v = V[i][~np.isnan(V[i])]
    d, m = clean(np.diff(v)), len(v)
    move = np.abs(d).sum()
    over = np.where(np.abs(v) > EXTREME)[0]
    peak, b = np.abs(v).argmax(), np.abs(d).argmax()
    same = np.where((SEG == SEG[i]) & ~np.isnan(V[:, D30]))[0]
    lev, mov = np.abs(V[same, D30]), np.abs(clean(np.diff(V[same, : D30 + 1], axis=1))).sum(1)
    me = np.where(same == i)[0][0]
    sup = [j for j in range(m) if ((SEG == SEG[i]) & (AGE >= H[j])).sum() >= THRESHOLD]
    shift = []
    for j in sup:
        x = V[(SEG == SEG[i]) & ~np.isnan(V[:, j]), j]
        wo = (x.sum() - V[i, j]) / (len(x) - 1)
        shift.append(x.mean() - wo)
        influence.append(dict(case=CASE[i], segment=SEG[i], horizon=H[j], n=len(x), mean=x.mean(), mean_without=wo,
                              shift=x.mean() - wo, most_influential=f"{SEG[i]} D{H[j]}" in top.get(i, []),
                              sign_flips=bool(x.mean() * wo < 0)))
    a30 = [r for r in influence if r["case"] == CASE[i]]
    g = lambda key: a30[-1][key] - a30[D30][key]
    first = int(H[over[0]]) if len(over) else None
    cases.append(dict(
        case=CASE[i], user_id=UID[i], segment=SEG[i], days_observed=AGE[i], last_eligible=H[m - 1],
        last_settled=H[H <= AGE[i] - LAG].max(), reason="beyond 5,000" if i in extreme else "influential only",
        d7_value=v[0], d30_value=v[D30], early_movement=np.abs(d[:D30]).sum(),
        pct_early_movement_d30=100 * (mov < mov[me]).mean(), pct_abs_level_d30=100 * (lev < lev[me]).mean(), n_segment_d30=len(same),
        first_extreme=first, became_extreme=None if first is None else "by D30" if first <= 30 else "after D30",
        biggest_gain=d.max() if d.max() > 0 else None, gain_interval=f"D{H[d.argmax()]}-D{H[d.argmax() + 1]}" if d.max() > 0 else None,
        biggest_loss=d.min() if d.min() < 0 else None, loss_interval=f"D{H[d.argmin()]}-D{H[d.argmin() + 1]}" if d.min() < 0 else None,
        share_in_one_interval=np.abs(d[b]) / move, dominant_settled=bool(AGE[i] >= H[b + 1] + LAG),
        dominant_days_before_snapshot=f"{AGE[i] - H[b]} to {AGE[i] - H[b + 1]}",
        movement_before_dominant=np.abs(d[:b]).sum(), intervals=len(d), intervals_changed=int((d != 0).sum()),
        gains=int((d > 0).sum()), losses=int((d < 0).sum()), peak_value=v[peak], last_value=v[-1],
        last_over_peak=v[-1] / v[peak], net_over_gross=abs(v[-1] - v[0]) / move,
        sign_changes=int((np.diff(np.sign(v[v != 0])) != 0).sum()),
        horizons_extreme=len(over), horizons_extreme_possible=m - (over[0] if len(over) else m),
        cells_most_influential=len(top.get(i, [])), largest_shift=shift[int(np.abs(shift).argmax())],
        largest_shift_at=H[sup[int(np.abs(shift).argmax())]], growth_to=a30[-1]["horizon"],
        growth_from_d30=g("mean"), growth_from_d30_without=g("mean_without")))
    for j in range(m):
        x = V[(SEG == SEG[i]) & ~np.isnan(V[:, j]), j]
        traj.append(dict(case=CASE[i], segment=SEG[i], horizon=H[j], vtd=v[j], settled=bool(AGE[i] >= H[j] + LAG),
                         change=d[j - 1] if j else None, change_per_day=d[j - 1] / (H[j] - H[j - 1]) if j else None,
                         segment_n=len(x), segment_p01=np.quantile(x, .01), segment_median=np.median(x), segment_p99=np.quantile(x, .99)))
    # How many others looked at least as extreme at a cutoff, and how many of them crossed later
    cuts = {"D30": D30}
    if len(over) and over[0] > 1:
        cuts["last horizon before 5,000"] = over[0] - 1
    for name, c in cuts.items():
        if len(over) and over[0] <= c:
            continue  # already extreme at this cutoff: nothing left to detect
        k = np.where((SEG == SEG[i]) & ~np.isnan(V[:, c]) & ~(np.abs(np.nan_to_num(V[:, : c + 1])) > EXTREME).any(1))[0]
        L, M = np.abs(V[k, c]), np.abs(clean(np.diff(V[k, : c + 1], axis=1))).sum(1)
        q = np.where(k == i)[0][0]
        for rule, f in {"level": L >= L[q], "movement": M >= M[q], "level and movement": (L >= L[q]) & (M >= M[q])}.items():
            f = f.copy()
            f[q] = False
            o = k[f]
            known = o[~np.isnan(V[o, over[0]])] if len(over) else o[:0]
            detect.append(dict(case=CASE[i], segment=SEG[i], cutoff=name, cutoff_day=H[c], rule=rule, case_abs_level=L[q], case_movement=M[q],
                               others_not_yet_extreme=len(k) - 1, others_as_extreme=len(o), share=len(o) / (len(k) - 1),
                               others_followed_to_crossing_day=len(known) if len(over) else None,
                               others_that_also_crossed=int((np.abs(np.nan_to_num(V[o])) > EXTREME).any(1).sum())))
# One rule must be loose enough for the least visible case: flag anyone at or above the lowest D30 level among those who crossed later
late_i = [i for i in order if i in extreme and not (np.abs(V[i, : D30 + 1]) > EXTREME).any()]
cut = min(abs(V[i, D30]) for i in late_i)
pool = np.isin(SEG, MAIN) & ~np.isnan(V[:, D30]) & ~(np.abs(np.nan_to_num(V[:, : D30 + 1])) > EXTREME).any(1)
flag = pool & (np.abs(np.nan_to_num(V[:, D30])) >= cut)
detect.append(dict(case="all late cases", segment="all four", cutoff="D30", cutoff_day=30, rule="one level rule that catches all", case_abs_level=cut, case_movement=None,
                   others_not_yet_extreme=int(pool.sum()) - len(late_i), others_as_extreme=int(flag.sum()) - len(late_i),
                   share=(flag.sum() - len(late_i)) / (pool.sum() - len(late_i)), others_followed_to_crossing_day=None, others_that_also_crossed=0))
C = save(cases, "cases")
save(traj, "trajectories"), save(influence, "influence")
DT = save(detect, "detection")

# ---------- 2. signed decomposition, adjacent horizons ----------
COMP = ["p_pos", "p_neg", "m_pos", "m_neg"]


def parts(S, n):
    """S: sums of [gain count, loss count, gain total, loss total]."""
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.stack([S[..., 0] / n, S[..., 1] / n, S[..., 2] / S[..., 0], S[..., 3] / S[..., 1]], -1)


def signed(d):
    return np.stack([d > 0, d < 0, np.where(d > 0, d, 0), np.where(d < 0, -d, 0)], -1).astype(float)


dec = []
for s in SEGMENTS + ["all four"]:
    ms = np.isin(SEG, MAIN) if s == "all four" else SEG == s
    for j in range(len(H) - 1):
        for rule, lag in {"settled": LAG, "official": 0}.items():
            k = ms & (AGE >= H[j + 1] + lag)
            n = int(k.sum())
            if n < 100:
                continue
            d = clean(V[k, j + 1] - V[k, j])
            days, big = H[j + 1] - H[j], np.abs(d) >= BIG
            S = np.c_[signed(d), np.where(big, d, 0), np.where(big, 0, d)]
            p = parts(S.sum(0), n)
            B = boot(S)
            net = d.mean()
            ident = np.nan_to_num(p[0] * p[2]) - np.nan_to_num(p[1] * p[3])
            assert abs(ident - net) < 1e-8
            row = dict(segment=s, rule=rule, start=H[j], end=H[j + 1], days=days, n=n, supported=n >= THRESHOLD,
                       p_pos=p[0], p_neg=p[1], p_zero=1 - p[0] - p[1], m_pos=p[2], m_neg=p[3],
                       gain_part=p[0] * p[2] if p[0] else 0.0, loss_part=p[1] * p[3] if p[1] else 0.0, net=net, net_per_day=net / days)
            for name, x in {"net": B[:, 4:].sum(1) / n, "p_pos": B[:, 0] / n, "p_neg": B[:, 1] / n}.items():
                row[f"{name}_lo90"], row[f"{name}_hi90"] = ci(x)
            row |= dict(n_large=int(big.sum()), n_large_gain=int((big & (d > 0)).sum()), n_large_loss=int((big & (d < 0)).sum()),
                        net_large=S[:, 4].mean(), net_ordinary=S[:, 5].mean(), net_ordinary_lo90=ci(B[:, 5] / n)[0], net_ordinary_hi90=ci(B[:, 5] / n)[1],
                        large_share_of_movement=np.abs(d[big]).sum() / max(np.abs(d).sum(), EPS), identity_error=ident - net)
            dec.append(row)
DEC = save(dec, "decomposition")

# ---------- 3. slowing: equal 30-day windows, one fixed cohort ----------
WIN = [(30, 60), (60, 90), (90, 120), (120, 150), (150, 180)]


def logsize(S, c):
    with np.errstate(divide="ignore", invalid="ignore"):
        return S / c


win, slow = [], []
for s in MAIN + ["all four"]:
    ms = np.isin(SEG, MAIN) if s == "all four" else SEG == s
    for rule, lag in {"settled": LAG, "official": 0}.items():
        for end in (120, 150, 180):
            k = np.where(ms & (AGE >= end + lag))[0]
            n, W = len(k), [w for w in WIN if w[1] <= end]
            if n < 100:
                continue
            D = np.stack([clean(V[k, J[b]] - V[k, J[a]]) for a, b in W], 1)  # users x windows
            for size, keep in {"all changes": np.ones_like(D, bool), "changes under 1,000": np.abs(D) < BIG}.items():
                X = np.where(keep, D, 0)
                S = np.concatenate([signed(X), np.log(np.where(X != 0, np.abs(X), 1))[..., None]], -1)  # users x windows x 5
                B = boot(S.reshape(n, -1)).reshape(REPS, len(W), 5)
                A = np.concatenate([S.sum(0)[None], B])  # replicate 0 is the data
                P = parts(A, n)
                net = (A[..., 2] - A[..., 3]) / n
                every = np.concatenate([P, net[..., None], logsize(A[..., 4], A[..., 0] + A[..., 1])[..., None], (P[..., 0] + P[..., 1])[..., None],
                                        ((A[..., 2] - A[..., 3]) / (A[..., 2] + A[..., 3]))[..., None]], -1)
                names = COMP + ["net", "log_size", "p_any", "net_over_gross"]
                for w, (a, b) in enumerate(W):
                    r = dict(segment=s, rule=rule, cohort_end=end, sizes=size, start=a, end=b, n=n)
                    for q, name in enumerate(names):
                        r[name] = every[0, w, q]
                        r[f"{name}_lo90"], r[f"{name}_hi90"] = ci(every[1:, w, q])
                    if size == "all changes":
                        e = V[ms & (AGE >= b + lag)]
                        r["net_everyone_reaching_window"], r["n_everyone"] = (e[:, J[b]] - e[:, J[a]]).mean(), len(e)
                    win.append(r)
                f, l = P[:, 0], P[:, -1]
                mid = (f + l) / 2
                # exact split: change in p*m = (change in p) * mean m + (change in m) * mean p
                att = {"net": net[:, -1] - net[:, 0],
                       "from p_pos": (l - f)[:, 0] * mid[:, 2], "from m_pos": (l - f)[:, 2] * mid[:, 0],
                       "from p_neg": -(l - f)[:, 1] * mid[:, 3], "from m_neg": -(l - f)[:, 3] * mid[:, 1]}
                assert abs(sum(v[0] for q, v in att.items() if q != "net") - att["net"][0]) < 1e-8
                att["from frequency"] = att["from p_pos"] + att["from p_neg"]
                att["from size"] = att["from m_pos"] + att["from m_neg"]
                for q in range(4, 8):
                    if q > 4:
                        att[f"change in {names[q]}"] = every[:, -1, q] - every[:, 0, q]
                for q in range(4):
                    att[f"change in {names[q]}"] = every[:, -1, q] - every[:, 0, q]
                for name in ("net", "p_any"):  # is there still slowing once the first window is set aside?
                    att[f"last minus D60-D90, {name}"] = every[:, -1, names.index(name)] - every[:, 1, names.index(name)]
                t = np.arange(len(W)) - (len(W) - 1) / 2
                for name in ("net", "p_any", "log_size"):
                    att[f"slope per window, {name}"] = every[..., names.index(name)] @ t / (t @ t)
                for q, v in att.items():
                    lo, hi = ci(v[1:])
                    slow.append(dict(segment=s, rule=rule, cohort_end=end, sizes=size, first=f"D{W[0][0]}-D{W[0][1]}", last=f"D{W[-1][0]}-D{W[-1][1]}",
                                     n=n, quantity=q, value=v[0], lo90=lo, hi90=hi, excludes_zero=bool(lo > 0 or hi < 0)))
WI, SL = save(win, "windows"), save(slow, "slowing")

# ---------- 4. recurring patterns ----------
pat = []


def add(group, definition, pattern, denominator, hit, base):
    k, n = int((hit & base).sum()), int(base.sum())
    lo, hi = wilson(k, n)
    pat.append(dict(segment=group, early_cut=definition, pattern=pattern, denominator=denominator, count=k, n=n, share=k / n if n else None, lo90=lo, hi90=hi))


END = J[120]
k = np.where(np.isin(SEG, MAIN) & (AGE >= 120 + LAG))[0]
v, sg = V[k][:, : END + 1], SEG[k]
d = clean(np.diff(v, axis=1))
early, late = d[:, :D30], d[:, D30:]
early_move, late_move = np.abs(early).sum(1), np.abs(late).sum(1)
for definition, q in {"top 1%": .99, "top 5%": .95}.items():
    hi30, hi7 = np.zeros(len(k), bool), np.zeros(len(k), bool)
    cuts_used = []
    for s in MAIN:
        m30 = (SEG == s) & (AGE >= 30 + LAG)  # cut from early values of everyone settled at D30
        m7 = (SEG == s) & (AGE >= 7 + LAG)
        hi30[sg == s] = np.abs(v[sg == s, D30]) >= np.quantile(np.abs(V[m30, D30]), q)
        hi7[sg == s] = np.abs(v[sg == s, 0]) >= np.quantile(np.abs(V[m7, 0]), q)
        cuts_used.append((s, definition, round(float(np.quantile(np.abs(V[m30, D30]), q)), 1), round(float(np.quantile(np.abs(V[m7, 0]), q)), 1)))
    print("early cuts (segment, definition, D30 level, D7 level):", cuts_used)
    ratio = v[:, END] / np.where(v[:, D30] == 0, np.nan, v[:, D30])
    later = np.abs(v[:, D30 + 1:]).max(1)
    quiet = early_move == 0
    for s in ["all four"] + MAIN:
        g = np.ones(len(k), bool) if s == "all four" else sg == s
        add(s, definition, "early ordinary, later beyond 1,000", "not early high", later >= BIG, g & ~hi30)
        add(s, definition, "early ordinary, later beyond 5,000", "not early high", later > EXTREME, g & ~hi30)
        add(s, definition, "early high, later beyond 1,000", "early high", later >= BIG, g & hi30)
        add(s, definition, "early high, later beyond 5,000", "early high", later > EXTREME, g & hi30)
        add(s, definition, "early high, first beyond 1,000 after D30", "early high, never beyond 1,000 by D30", later >= BIG, g & hi30 & (np.abs(v[:, : D30 + 1]).max(1) < BIG))
        for sign, w in {"": np.ones(len(k), bool), " (positive)": v[:, D30] > 0, " (negative)": v[:, D30] < 0}.items():
            add(s, definition, "early high, stays (same sign, at least half)" + sign, "early high" + sign, ratio >= .5, g & hi30 & w)
            add(s, definition, "early high, shrinks (same sign, under half)" + sign, "early high" + sign, (ratio >= 0) & (ratio < .5), g & hi30 & w)
            add(s, definition, "early high, reverses sign" + sign, "early high" + sign, ratio < 0, g & hi30 & w)
        add(s, definition, "high D7 value, no change by D30", "everyone", hi7 & quiet, g)
        add(s, definition, "high D7 value, no change by D30", "high D7 value", quiet, g & hi7)
        add(s, definition, "of those: any change after D30", "high D7 value, no change by D30", late_move > 0, g & hi7 & quiet)
        add(s, definition, "of those: later moved 1,000 or more", "high D7 value, no change by D30", late_move >= BIG, g & hi7 & quiet)
dom = np.abs(late).max(1) / np.where(late_move > 0, late_move, np.nan)
n_late, n_big = (late != 0).sum(1), (np.abs(d) >= BIG).sum(1)
for cut in (.8, .9):
    for s in ["all four"] + MAIN:
        g = np.ones(len(k), bool) if s == "all four" else sg == s
        name = f"one interval holds {cut:.0%} of later movement"
        add(s, "none", name, "two or more later changes", dom >= cut, g & (n_late >= 2))
        add(s, "none", name, "later moved 1,000 or more", dom >= cut, g & (late_move >= BIG))
# recurrence and sign of changes of 1,000 or more: is a large change a one-off?
gb, lb = (d >= BIG).any(1), (d <= -BIG).any(1)
allk = np.ones(len(k), bool)
add("all four", "none", "any change of 1,000 or more, D7-D120", "everyone", n_big >= 1, allk)
add("all four", "none", "two or more such changes", "at least one such change", n_big >= 2, n_big >= 1)
add("all four", "none", "such changes in both directions", "two or more such changes", gb & lb, n_big >= 2)
eb, la = (np.abs(early) >= BIG).any(1), (np.abs(late) >= BIG).any(1)
add("all four", "none", "such a change after D30", "had one by D30", la, eb)
add("all four", "none", "such a change after D30", "none by D30", la, ~eb)
add("all four", "none", "such a change after D30", "no change at all by D30", la, early_move == 0)
rate = (np.abs(d) >= BIG).mean(0)
p2 = 1 - np.prod(1 - rate) - sum(rate[a] * np.prod(np.delete(1 - rate, a)) for a in range(len(rate)))
pairs = [(x[a], x[a + 1]) for x in (r[np.abs(r) >= BIG] for r in d) for a in range(len(x) - 1)]
opp, pos = sum(a * b < 0 for a, b in pairs), (d >= BIG).sum() / (np.abs(d) >= BIG).sum()
add("all four", "none", f"next such change has the opposite sign (independent signs give {2 * pos * (1 - pos):.2f})", "consecutive pairs of such changes",
    np.arange(len(pairs)) < opp, np.ones(len(pairs), bool))
PA = save(pat, "patterns")

# ---------- 5. preprocessing ----------
pre = []
for s, h in [("aurora", 120), ("aurora", 180), ("borealis", 60), ("borealis", 150), ("cobalt", 120), ("cobalt", 150), ("dune", 210)]:
    j = J[h]
    u = np.where((SEG == s) & ~np.isnan(V[:, j]))[0]
    x, n = V[u, j], len(u)
    lo, hi = np.quantile(x, [.005, .995])
    t = np.abs(x.mean() - (x.sum() - x) / (n - 1)).argmax()
    ch = (clean(np.diff(V[u, : j + 1], axis=1)) != 0).any(1)
    L = np.mean(np.sign(x) * np.log1p(np.abs(x)))
    curve = [np.nanmean(V[SEG == s, i]) for i in range(j + 1)]
    a, b = x >= BIG, x <= -BIG
    body = x[~a & ~b].sum() / n
    est = {"raw mean": (x.mean(), n), "delete most influential user": (np.delete(x, t).mean(), n - 1), "delete everyone beyond 5,000": (x[np.abs(x) <= EXTREME].mean(), int((np.abs(x) <= EXTREME).sum())), "winsorise 0.5% each side": (np.clip(x, lo, hi).mean(), n),
           "trim 0.5% each side": (x[(x >= lo) & (x <= hi)].mean(), int(((x >= lo) & (x <= hi)).sum())), "median": (np.median(x), n),
           "mean of signed log, back-transformed": (np.sign(L) * np.expm1(abs(L)), n), "exclude users with no change since D7": (x[ch].mean(), int(ch.sum())),
           "running maximum of segment means": (max(curve), n), "running maximum per user": (V[u, : j + 1].max(1).mean(), n),
           "separate tails at 1,000, recombined": (body + a.mean() * (x[a].mean() if a.any() else 0) + b.mean() * (x[b].mean() if b.any() else 0), n),
           "separate tails, upper tail only": (body + a.mean() * (x[a].mean() if a.any() else 0), n)}
    for m, (e, used) in est.items():
        pre.append(dict(segment=s, horizon=h, method=m, estimate=e, users_used=used, users=n, implied_total=e * n, true_total=x.sum(),
                        total_error=e * n - x.sum(), tail_users_up=int(a.sum()), tail_users_down=int(b.sum())))
PR = save(pre, "preprocessing")

if __name__ == "__main__":
    pl.Config.set_tbl_rows(400), pl.Config.set_tbl_cols(60), pl.Config.set_tbl_width_chars(250), pl.Config.set_float_precision(3), pl.Config.set_fmt_str_lengths(70)
    for r in cases:
        print({a: round(float(b), 3) if isinstance(b, (float, np.floating)) else b for a, b in r.items()})
    print(DT.drop("segment"))
    print(DEC.filter(pl.col("rule") == "settled").select("segment", "start", "end", "n", "p_pos", "p_neg", "p_zero", "m_pos", "m_neg", "net", "net_lo90", "net_hi90", "net_per_day", "n_large", "net_large", "net_ordinary", "net_ordinary_lo90", "net_ordinary_hi90"))
    print("independent large changes would give two or more in", p2 / (1 - np.prod(1 - rate)), "of those with one; large-change rate per 1,000 per interval", rate * 1000)
    print(PR.pivot(on="method", index=["segment", "horizon", "users", "true_total"], values="estimate"))
