"""Final review, agent B: cohort composition, users past support, Markets A and B, range contents.

Retrospective diagnostics on data already seen. No forecasting candidate is added and no rule is changed.

Usage: uv run python research/final_review_b.py
"""
import numpy as np
import polars as pl

import recommend as rec
import validation as va
from agent_b import REF, anchored
from common import HORIZONS, ROOT, SEED, THRESHOLD
from models import MODELS

H, IDX = va.H, {h: i for i, h in enumerate(HORIZONS)}
REPS = 2000
RULE = {"official": 0, "settled": 13}
OUT = ROOT / "results"


def q90(x):
    return [float(v) for v in np.quantile(x, [.05, .95])]


def save(rows, name):
    t = pl.DataFrame(rows, infer_schema_length=None)
    t.write_csv(OUT / f"review_b_{name}.csv", float_precision=4)
    return t


# ---------------------------------------------------------------- 1. cohort composition
def grid(age, V, lag, w):
    """G[r, t, h]: mean V(h) over users mature at t, for h <= t. N[t]: users. One bootstrap weight matrix for every cell."""
    G, N = np.full((len(w), len(H), len(H)), np.nan), np.zeros(len(H), int)
    for t in range(len(H)):
        ok = age >= H[t] + lag
        N[t] = ok.sum()
        if N[t] >= 100:
            G[:, t, :t + 1] = w[:, ok] @ V[ok, :t + 1] / w[:, ok].sum(1, keepdims=True)
    return G, N


def cohorts(u):
    curves, steps, bands = [], [], []
    for si, s in enumerate(va.MAIN):
        m = u.segment == s
        age, V = u.observed[m], u.value[m]
        w = va.weights(len(age), REPS, np.random.default_rng([SEED, si]))
        for rule, lag in RULE.items():
            G, N = grid(age, V, lag, w)
            last = int((N >= THRESHOLD).sum()) - 1
            off = np.stack([G[:, j, j] for j in range(len(H))], 1)
            within = np.stack([G[:, j, j] - G[:, j, j - 1] for j in range(1, len(H))], 1)
            mix = np.stack([G[:, j, j - 1] - G[:, j - 1, j - 1] for j in range(1, len(H))], 1)
            chain = off[:, :1] + np.c_[np.zeros(len(w)), np.cumsum(within, 1)]
            for j in range(last + 1):
                gap = off[:, j] - chain[:, j]
                r = {"segment": s, "rule": rule, "horizon": HORIZONS[j], "n": int(N[j]), "official": off[0, j], "chained": chain[0, j], "official_minus_chained": gap[0]}
                r |= dict(zip(("gap_lo90", "gap_hi90"), q90(gap[1:]))) | dict(zip(("chained_lo90", "chained_hi90"), q90(chain[1:, j])))
                for t in (120, 150, 180, 210):
                    k = IDX[t]
                    r[f"fixed_D{t}"] = float(G[0, k, j]) if j <= k <= last else None
                r["identity_error"] = abs(gap[0] - mix[0, :j].sum())
                curves.append(r)
            pairs = [(a, b) for a in range(last) for b in range(a + 1, last + 1) if b == a + 1 or H[a] in (7, 30, 60, 90, 120)]
            for a, b in pairs:
                tot, same, comp = off[:, b] - off[:, a], G[:, b, b] - G[:, b, a], G[:, b, a] - off[:, a]
                stay, left = age >= H[b] + lag, (age >= H[a] + lag) & (age < H[b] + lag)
                r = {"segment": s, "rule": rule, "from": HORIZONS[a], "to": HORIZONS[b], "n_from": int(N[a]), "n_to": int(N[b]), "official_from": off[0, a], "official_to": off[0, b],
                     "movement": tot[0], "same_users_change": same[0], "eligibility_change": comp[0], "stayers_at_from": float(V[stay, a].mean()), "too_young_at_from": float(V[left, a].mean()) if left.any() else None}
                for n, x in (("movement", tot), ("same", same), ("eligibility", comp)):
                    r |= dict(zip((f"{n}_lo90", f"{n}_hi90"), q90(x[1:])))
                r["identity_error"] = abs(tot[0] - same[0] - comp[0])
                # same term from shares: leavers' share times (stayers - leavers)
                r["share_form_error"] = abs(comp[0] - left.sum() / N[a] * (V[stay, a].mean() - (V[left, a].mean() if left.any() else V[stay, a].mean())))
                steps.append(r)
            cut = [x for x in (60, 90, 120, 150, 180, 210) if N[IDX[x]] >= THRESHOLD]
            for h in (30, 60, 90, 120, 150):     # same horizon, users grouped by how long ago they arrived
                edges = [c for c in cut if c >= h] + [10 ** 6]
                for lo, hi in zip(edges, edges[1:]):
                    g = (age >= lo + lag) & (age < hi + lag)
                    if g.sum() >= 50:
                        b = w[:, g] @ V[g, IDX[h]] / w[:, g].sum(1)
                        bands.append({"segment": s, "rule": rule, "horizon": h, "mature_at_least": lo, "mature_below": None if hi == 10 ** 6 else hi, "n": int(g.sum()), "mean": b[0],
                                      **dict(zip(("lo90", "hi90"), q90(b[1:]))), "without_top_user": rec.without_top(V[g, IDX[h]])})
    return save(curves, "curves"), save(steps, "decomposition"), save(bands, "arrival_bands")


# ---------------------------------------------------------------- 2. users past support
def below_threshold(u, ids):
    rows, users = [], []
    for si, (s, start) in enumerate((("borealis", 150), ("cobalt", 150), ("dune", 210))):
        m = u.segment == s
        age, V, name = u.observed[m], u.value[m], ids[m]
        a = IDX[start]
        base = age >= start
        k = (V[base, a] - V[base, 0]).mean() / np.log(start / 7)
        for j in range(a + 1, len(H)):
            h = HORIZONS[j]
            for rule, lag in RULE.items():
                ok = age >= h + lag
                n = int(ok.sum())
                if n < 30:
                    continue
                d, rng = V[ok, j] - V[ok, a], np.random.default_rng([SEED, si, j, lag])
                boot = d[rng.integers(0, n, (REPS * 5, n))]
                mean, se = boot.mean(1), boot.std(1) / np.sqrt(n)
                t = (mean - d.mean()) / np.where(se > 0, se, np.nan)
                tq = np.nanquantile(t, [.05, .95])
                up, dn = int(d.argmax()), int(d.argmin())
                drop = lambda i: np.delete(d, i)
                r = {"segment": s, "from": start, "to": h, "rule": rule, "n": n, "observed_mean": float(V[ok, j].mean()), "same_users_at_start": float(V[ok, a].mean()),
                     "all_users_at_start": float(V[age >= start + lag, a].mean()), "change": float(d.mean()), "lo90": q90(mean)[0], "hi90": q90(mean)[1],
                     "t_lo90": float(d.mean() - tq[1] * d.std() / np.sqrt(n)), "t_hi90": float(d.mean() - tq[0] * d.std() / np.sqrt(n)), "se": float(d.std(ddof=1) / np.sqrt(n)),
                     "users_changed": int((d != 0).sum()), "users_up": int((d > 0).sum()), "users_down": int((d < 0).sum()),
                     "top_gain": float(d[up]), "top_gain_share": float(d[up] / n), "top_loss": float(d[dn]), "top_loss_share": float(d[dn] / n),
                     "without_top_gain": float(drop(up).mean()), "without_top_loss": float(drop(dn).mean()), "without_both": float(drop([up, dn]).mean()), "one_loss_to_erase": float(d.sum())}
                lo, hi = [], []
                for n_, i in (("gain", up), ("loss", dn)):
                    e = drop(i)
                    r[f"lo90_without_{n_}"], r[f"hi90_without_{n_}"] = q90(e[rng.integers(0, n - 1, (REPS * 5, n - 1))].mean(1))
                ga, gb = ((REF[(x, s, h)] - REF[(x, s, start)]) if (x, s, h) in REF and (x, s, start) in REF else None for x in "AB")
                alt = {"none": 0.0, "log": float(k * np.log(h / start)), "line": float(k * np.log(start / 7) * (h - start) / (start - 7)), "A": ga, "B": gb}
                for key, g in alt.items():
                    r[f"implied_{key}"] = g
                    views = [(r["lo90"], r["hi90"]), (r["t_lo90"], r["t_hi90"]), (r["lo90_without_gain"], r["hi90_without_gain"]), (r["lo90_without_loss"], r["hi90_without_loss"])]
                    r[f"inside_{key}"] = None if g is None else sum(x <= g <= y for x, y in views)   # of four intervals
                rows.append(r)
                if s == "dune" and rule == "official":
                    users += [{"segment": s, "to": h, "user_id": name[ok][i], "days_observed": int(age[ok][i]), "at_start": float(V[ok, a][i]), "change": float(d[i]), "share_of_mean": float(d[i] / n)}
                              for i in np.r_[np.argsort(d)[:3], np.argsort(-d)[:3]]]
    save(users, "dune_users")
    return save(rows, "below_threshold")


def aurora_last_step(u):
    """Aurora has nobody past D180. The last step the frozen test could not use (615 users officially, 106 settled)."""
    m = u.segment == "aurora"
    age, V, rows = u.observed[m], u.value[m], []
    for base, h in ((90, 120), (120, 150), (150, 180), (120, 180)):
        for rule, lag in RULE.items():
            ok, b = age >= h + lag, IDX[base]
            past = age - (h - base) >= base + lag    # who was mature at the base h - base days ago: the same users
            assert (past == ok).all()
            d = V[ok, IDX[h]] - V[ok, b]
            rng = np.random.default_rng([SEED, base, h, lag])
            k = (V[ok, b] - V[ok, 0]).mean() / np.log(base / 7)
            i = np.abs(d - d.mean()).argmax()
            rows.append({"from": base, "to": h, "rule": rule, "n": int(ok.sum()), "change": float(d.mean()), **dict(zip(("lo90", "hi90"), q90(d[rng.integers(0, len(d), (REPS * 5, len(d)))].mean(1)))),
                         "without_top": float(np.delete(d, i).mean()), "top_change": float(d[i]), "implied_log": float(k * np.log(h / base)), "implied_line": float(k * np.log(base / 7) * (h - base) / (base - 7)),
                         "implied_A": REF[("A", "aurora", h)] - REF[("A", "aurora", base)], "implied_B": REF[("B", "aurora", h)] - REF[("B", "aurora", base)]})
    return save(rows, "aurora_steps")


# ---------------------------------------------------------------- 3. Market A against log growth
def errors(res, key):
    return np.array([r[key] - r["truth"] for r in res.values()])


def rmse(e):
    return np.sqrt((e ** 2).mean(0))


def reference(u, ids):
    """Rerun the frozen harness for aurora and dune with flat, log, and growth borrowed from each supported curve."""
    def borrow(market, seg):
        def f(st, base, s, targets):
            b = HORIZONS[base[s]]
            g = np.array([REF.get((market, seg, HORIZONS[j]), np.nan) - REF.get((market, seg, b), np.nan) for j in targets])
            return np.tile(g, (len(st[s].mean), 1))
        return f
    cells, summary, infl = [], [], []
    for s in ("aurora", "dune"):
        keep = u.segment == s
        v, who = u.take(keep), ids[keep]
        own = {"flat": MODELS["flat"], "log": MODELS["log"], "A": anchored("add", "A"), "B": anchored("add", "B")}
        other = {f"{m}:{g}": borrow(m, g) for m in "AB" for g in ("aurora", "borealis", "dune", "ember", "fjord") if g != s}
        res = va.run(v, own | other, reps=REPS)
        today, med = va.snapshot(v, 0), {}
        for (_, back, b, h), r in res.items():
            ok = ~np.isnan(today[:, IDX[h]])
            d = today[ok, IDX[h]] - today[ok, IDX[b]]
            med[h] = np.median(v.observed[ok])
            old = v.observed[ok] >= med[h]
            cells.append({"segment": s, "days_back": back, "base": b, "target": h, "lead": h - b, "n_truth": int(ok.sum()), "truth": float(r["truth"][0]), "truth_se": float(r["truth"][1:].std()),
                          **{f"{m}_growth": float(r[m][0]) for m in own}, **{f"{m}_error": float(r[m][0] - r["truth"][0]) for m in own},
                          "truth_older_half": float(d[old].mean()), "truth_newer_half": float(d[~old].mean())})
        E = {m: errors(res, m) for m in res[next(iter(res))] if m != "truth"}
        c = pl.DataFrame([x for x in cells if x["segment"] == s])
        groups = {"all": np.ones(len(c), bool)}
        groups |= {f"days_back={x}": (c["days_back"] == x).to_numpy() for x in c["days_back"].unique(maintain_order=True)}
        groups |= {f"lead={x}": (c["lead"] == x).to_numpy() for x in sorted(c["lead"].unique())}
        groups |= {f"target={x}": (c["target"] == x).to_numpy() for x in sorted(c["target"].unique())}
        for g, ix in groups.items():
            R = {m: rmse(E[m][ix]) for m in own}
            diff = R["A"] - R["log"]
            summary.append({"segment": s, "view": g, "cells": int(ix.sum()), **{f"rmse_{m}": float(R[m][0]) for m in own}, "A_minus_log": float(diff[0]), **dict(zip(("diff_lo90", "diff_hi90"), q90(diff[1:]))),
                            "share_A_better": float((diff[1:] < 0).mean())})
        for half in ("older", "newer"):
            e = {m: c[f"{m}_growth"].to_numpy() - c[f"truth_{half}_half"].to_numpy() for m in own}
            summary.append({"segment": s, "view": f"truth from {half} half", "cells": len(c), **{f"rmse_{m}": float(rmse(x)) for m, x in e.items()}, "A_minus_log": float(rmse(e["A"]) - rmse(e["log"]))})
        for m in other:                                                  # placebo: growth of the wrong segment
            ok = np.isfinite(E[m][:, 0])
            if ok.all():
                summary.append({"segment": s, "view": f"borrowed from {m}", "cells": int(ok.sum()), "rmse_borrowed": float(rmse(E[m])[0]), "mean_error_borrowed": float(E[m][:, 0].mean())})
        # encompassing: what weight on A, the rest on log, fits the truth best in sample?
        T, L, A = (np.array([r[m] for r in res.values()]) for m in ("truth", "log", "A"))
        wgt = ((T - L) * (A - L)).sum(0) / ((A - L) ** 2).sum(0)
        summary.append({"segment": s, "view": "in-sample best weight on A (rest on log)", "cells": len(c), "A_minus_log": float(wgt[0]), **dict(zip(("diff_lo90", "diff_hi90"), q90(wgt[1:])))})
        seen = np.where(v.observed[:, None] >= H + 13, v.value, 0.0)
        pool = np.unique(np.r_[np.argsort(-np.abs(seen).max(1))[:20], np.argsort(-np.abs(np.diff(seen, axis=1) * (v.observed[:, None] >= H[1:] + 13)).max(1))[:20]])
        full = {m: float(rmse(E[m])[0]) for m in own}
        infl.append({"segment": s, "removed": "nobody", "peak_abs": None, "cells": len(c), **{f"rmse_{m}": full[m] for m in own}, "A_minus_log": full["A"] - full["log"]})
        effect = {}
        for i in pool:
            r = va.run(v.take(np.arange(len(who)) != i), own, reps=0)
            e = {m: float(rmse(errors(r, m))[0]) for m in own}
            effect[i] = e["A"] - e["log"]
            infl.append({"segment": s, "removed": str(who[i]), "peak_abs": float(np.abs(seen[i]).max()), "cells": len(r), **{f"rmse_{m}": e[m] for m in own}, "A_minus_log": effect[i]})
        top3 = sorted(effect, key=lambda i: -abs(effect[i] - (full["A"] - full["log"])))[:3]
        r = va.run(v.take(~np.isin(np.arange(len(who)), top3)), own, reps=0)
        e = {m: float(rmse(errors(r, m))[0]) for m in own}
        infl.append({"segment": s, "removed": "three most influential: " + ", ".join(str(who[i]) for i in top3), "peak_abs": None, "cells": len(r), **{f"rmse_{m}": e[m] for m in own}, "A_minus_log": e["A"] - e["log"]})
    return save(cells, "reference_cells"), save(summary, "reference_summary"), save(infl, "reference_influence")


# ---------------------------------------------------------------- 4. what the A rule does, and what the ranges contain
def eligibility():
    """Rerun recommend.py with a market's references removed. Fjord keeps B: recommend.py has no reason text for fjord without it and stops."""
    real, runs = rec.load_ref, {}
    for name, drop in (("as published", None), ("without A", "A"), ("without B", "B")):
        rec.load_ref = (lambda d: lambda: real().filter((pl.col("market") != d) | (pl.col("segment") == "fjord")) if d else real())(drop)
        runs[name] = rec.recommend(reps=2000)
    rec.load_ref = real
    base, rows = runs["as published"], []
    for name in ("without A", "without B"):
        for p, q in zip(base.to_dicts(), runs[name].to_dicts()):
            same = p["status"] == q["status"] and all((p[c] is None) == (q[c] is None) and (p[c] is None or abs(p[c] - q[c]) < 1e-9) for c in ("recommended", "range_low", "range_high"))
            if not same:
                rows.append({"removed": name, "segment": p["segment"], "horizon": p["horizon"], "status": p["status"], "new_status": q["status"], "recommended": p["recommended"], "new_recommended": q["recommended"],
                             "low": p["range_low"], "high": p["range_high"], "new_low": q["range_low"], "new_high": q["range_high"]})
    for r in base.filter(pl.col("segment").is_in(list(rec.LEAD)) & ~pl.col("meets_500")).to_dicts():
        lead = r["horizon"] - (180 if r["segment"] == "aurora" else 210)
        if lead <= rec.LEAD[r["segment"]] and r["status"] != "Planning estimate":
            rows.append({"removed": "requirement for a Market A cell", "segment": r["segment"], "horizon": r["horizon"], "status": r["status"], "new_status": "Planning estimate", "recommended": None,
                         "new_recommended": r["if_slowing"], "low": r["range_low"], "high": r["range_high"]})
    save(rows, "eligibility")
    audit = []
    for r in base.filter(pl.col("status").is_in(["Planning estimate", "Scenario range"])).to_dicts():
        case = {c: r[c] for c in ("if_flat", "if_slowing", "if_straight", "if_grows_like_A", "if_grows_like_B")}
        case |= {"own_mean": r["official_mean"] if r["official_n"] >= 100 else None, "own_lo90": r["lo90"], "own_hi90": r["hi90"]}
        out = [c for c, v in case.items() if v is not None and not r["range_low"] - 1e-9 <= v <= r["range_high"] + 1e-9]
        audit.append({"segment": r["segment"], "horizon": r["horizon"], "status": r["status"], "recommended": r["recommended"], "low": r["range_low"], "high": r["range_high"], **case, "outside_range": ", ".join(out)})
    return pl.DataFrame(rows, infer_schema_length=None), save(audit, "range_contents")


def checks(u, ids):
    """Small numbers quoted in the findings, so that each one can be rerun."""
    rows = []
    def add(what, d, name=None):
        rng = np.random.default_rng([SEED, len(rows)])
        rows.append({"check": what, "n": len(d), "value": float(d.mean()), **dict(zip(("lo90", "hi90"), q90([d[rng.integers(0, len(d), len(d))].mean() for _ in range(REPS)]))), "user_removed": name})
    for s, base, h in (("aurora", 120, 150), ("aurora", 150, 180), ("dune", 180, 210)):
        ok = (u.segment == s) & (u.observed >= h)
        d, name = u.value[ok, IDX[h]] - u.value[ok, IDX[base]], ids[ok]
        add(f"{s} D{base}-D{h} change", d)
        i = np.abs(d - d.mean()).argmax()
        add(f"{s} D{base}-D{h} change without one user", np.delete(d, i), str(name[i]))
    ok = (u.segment == "dune") & (u.observed >= 210)
    v = u.value[ok]
    for label, keep, name in (("dune D210", np.ones(len(v), bool), None), ("dune D210 without user_07420", ids[ok] != "user_07420", "user_07420")):
        add(f"{label}: mean", v[keep, IDX[210]], name)
        add(f"{label}: log slope k", (v[keep, IDX[210]] - v[keep, 0]) / np.log(30), name)
        add(f"{label}: planning value at D330", v[keep, IDX[210]] + (v[keep, IDX[210]] - v[keep, 0]) / np.log(30) * np.log(330 / 210), name)
    for s in va.MAIN:                      # same horizon, older against newer users
        m = u.segment == s
        for h in (30, 60):
            old, new = (u.value[m & (u.observed >= 120), IDX[h]], u.value[m & (u.observed >= h) & (u.observed < 120), IDX[h]])
            rng = np.random.default_rng([SEED, len(rows)])
            b = [new[rng.integers(0, len(new), len(new))].mean() - old[rng.integers(0, len(old), len(old))].mean() for _ in range(REPS)]
            rows.append({"check": f"{s} D{h} mean, under 120 days old minus 120 or older", "n": len(new), "value": float(new.mean() - old.mean()), **dict(zip(("lo90", "hi90"), q90(b)))})
            rows.append({"check": f"{s} D{h}, same gap with the top user of each group left out", "n": len(new) - 1, "value": rec.without_top(new) - rec.without_top(old)})
    return save(rows, "checks")


if __name__ == "__main__":
    u, ids = va.load_users(), pl.read_parquet(ROOT / "data/market_c_user_level.parquet")["user_id"].to_numpy()
    c, d, _ = cohorts(u)
    print("largest identity errors", c["identity_error"].max(), d["identity_error"].max(), d["share_form_error"].max())
    below_threshold(u, ids)
    aurora_last_step(u)
    reference(u, ids)
    eligibility()
    checks(u, ids)
