"""Independent review C. Reads only the raw parquet files plus results/recommendation.csv (the thing being checked).

Imports nothing from research/. Retrospective diagnostics; no forecasting candidate. Run: uv run python research/final_review_c.py
"""
from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
H = np.array([7, 14, 20, 30, 40, 50, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360])
IX = {int(h): j for j, h in enumerate(H)}
SEG = ["aurora", "borealis", "cobalt", "dune", "ember", "fjord", "grove", "harbor"]
rng = np.random.default_rng(91)
raw = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
ref = pl.read_parquet(ROOT / "data/markets_ab_reference_curves.parquet")
rec = pl.read_csv(ROOT / "results/recommendation.csv", infer_schema_length=None)
D = {}
for s in SEG:
    d = raw.filter(pl.col("segment") == f"segment_{s}")
    D[s] = (d["days_observed"].to_numpy(), d.select([f"vtd_d{h}" for h in H]).to_numpy(), d["user_id"].to_numpy())
OKREF = {(r["market"], r["segment"][8:], r["horizon_days"]): r["vtd"] for r in ref.to_dicts() if r["value_type"] == "observed" and r["ftd_count"] >= 500}
R = {(r["segment"], r["horizon"]): r for r in rec.to_dicts()}


def save(name, rows):
    t = pl.DataFrame(rows, infer_schema_length=None)
    t.write_csv(ROOT / f"results/review_c_{name}.csv", float_precision=4)
    return t


def boot(v, reps=4000, q=(.05, .95)):
    return np.quantile([v[rng.integers(0, len(v), len(v))].mean() for _ in range(reps)], q)


def no_top(v):
    return np.delete(v, np.abs(v - v.mean()).argmax()).mean()


def cells():
    """Counts, means, sign flips, tolerance inputs, range rebuild, status rules."""
    out = []
    for s in SEG:
        age, V, _ = D[s]
        sup = [int(h) for h in H if (age >= h).sum() >= 500]
        last = sup[-1] if sup else None
        for j, h in enumerate(H):
            r, v = R[(s, int(h))], V[age >= h, j]
            row = {"segment": s, "horizon": int(h), "n": len(v), "n_matches": len(v) == r["official_n"], "mean": v.mean() if len(v) else None,
                   "mean_matches": (abs(v.mean() - r["official_mean"]) < 1e-3) if len(v) else r["official_mean"] is None, "status": r["status"]}
            if len(v) >= 100:
                lo, hi = boot(v, 2000)
                nt = no_top(v)
                row |= {"lo90": lo, "hi90": hi, "without_top": nt, "flips": bool(nt * v.mean() < 0)}
            # status implied by the written rules
            if len(v) >= 500:
                want = "Observed, one user sets the sign" if row["flips"] else "Observed"
            elif s in ("aurora", "dune") and last and h - last <= {"aurora": 100, "dune": 120}[s] and ("A", s, int(h)) in OKREF:
                want = "Planning estimate"
            elif 100 <= len(v) < 500 and len(v) >= .95 * len(age) and not row["flips"]:
                want = "Observed, low support"
            else:
                want = "Scenario range|Unavailable"
            row["status_follows_rule"] = r["status"] in want.split("|") if "|" in want else r["status"] == want
            row |= {"range_low": r["range_low"], "range_high": r["range_high"],
                    "own_interval_inside_range": (r["range_low"] <= r["lo90"] and r["range_high"] >= r["hi90"]) if r["lo90"] is not None and r["range_low"] is not None else None}
            if r["recommended"] is not None:
                row |= {"half": (r["range_high"] - r["range_low"]) / 2, "farthest": max(r["range_high"] - r["recommended"], r["recommended"] - r["range_low"]), "recommended": r["recommended"]}
            out.append(row)
    t = save("cells", out)
    print("136 cells:", t.height, "| counts ok", t["n_matches"].sum(), "| means ok", t["mean_matches"].sum(), "| status follows written rule", t["status_follows_rule"].sum())
    print("max difference between my 90% interval ends and the table's, recommended observed cells:",
          max(max(abs(x["lo90"] - R[(x["segment"], x["horizon"])]["lo90"]), abs(x["hi90"] - R[(x["segment"], x["horizon"])]["hi90"])) for x in out if x["status"] == "Observed"))
    print(t.filter(pl.col("flips") & (pl.col("n") >= 500)).select("segment", "horizon", "n", "mean", "without_top"))
    print("planning/scenario cells whose own 90% interval is not inside the range:", t.filter(pl.col("own_interval_inside_range") == False).select("segment", "horizon", "status").rows())
    for tol in (2, 5, 10, 15, 20, 30):
        o, p = (t.filter(pl.col("status") == x) for x in ("Observed", "Planning estimate"))
        print(f"tolerance {tol}: observed half {(o['half'] <= tol).sum()} farthest {(o['farthest'] <= tol).sum()} | planning half {(p['half'] <= tol).sum()} farthest {(p['farthest'] <= tol).sum()}")


def k_single(age, V, b, shift=0):
    m = age >= H[b] + shift
    return (V[m, b] - V[m, 0]).mean() / np.log(H[b] / 7)


def k_chain(age, V, b, shift=0):
    return sum((V[age >= H[i] + shift, i] - V[age >= H[i] + shift, i - 1]).mean() for i in range(1, b + 1)) / np.log(H[b] / 7)


def planning():
    out = []
    for s, last, targets in (("aurora", 180, (210, 240)), ("dune", 210, (240, 270, 300, 330))):
        age, V, uid = D[s]
        b = IX[last]
        top = None
        m = age >= last
        lvl, (lo, hi) = V[m, b].mean(), boot(V[m, b])
        if s == "dune":
            top = uid != "user_07420"
        sb = max(j for j in range(17) if (age >= H[j] + 13).sum() >= 500)
        slvl = V[age >= H[sb] + 13, sb].mean()
        idx = np.abs(V[m, b] - lvl).argmax()
        keep = np.ones(len(age), bool); keep[np.flatnonzero(m)[idx]] = False
        for h in targets:
            g1, g2 = k_single(age, V, b) * np.log(h / last), k_chain(age, V, b) * np.log(h / last)
            up = max(g1, OKREF[("A", s, h)] - OKREF[("A", s, last)])
            own = V[age >= h, IX[h]]
            out.append({"segment": s, "horizon": h, "published": R[(s, h)]["recommended"], "rebuilt": lvl + g1, "with_chained_rate": lvl + g2,
                        "range_rebuilt_low": lo, "range_rebuilt_high": hi + up, "flat": lvl, "market_A": lvl + OKREF[("A", s, h)] - OKREF[("A", s, last)],
                        "market_B": lvl + OKREF[("B", s, h)] - OKREF[("B", s, last)] if ("B", s, h) in OKREF else None,
                        "settled_start_horizon": int(H[sb]), "settled_start": slvl,
                        "settled_start_value": slvl + k_chain(age, V, sb, 13) * np.log(h / H[sb]),
                        "without_top_user": V[m & keep, b].mean() + k_single(age[keep], V[keep], b) * np.log(h / last), "top_user": uid[~keep][0],
                        "own_users": len(own), "own_mean": own.mean() if len(own) else None})
    t = save("planning", out)
    pl.Config(tbl_cols=30, tbl_width_chars=260, tbl_rows=60, float_precision=2)
    print(t)


def backtest():
    """Frozen rule: settled base (500 users at the past cutoff), growth scored on users settled at the target today."""
    out = []
    for s in SEG[:4]:
        for drop in (None, "user_07420") if s == "dune" else (None,):
            age, V, uid = D[s]
            if drop:
                age, V = age[uid != drop], V[uid != drop]
            for back in (30, 60, 90, 120):
                n = np.array([(age - back >= h + 13).sum() for h in H])
                b = int(np.flatnonzero(n < 500)[0]) - 1
                if b < 3:
                    continue
                a = age - back
                lvl0 = V[a >= H[b] + 13, b].mean()
                kc, ks = k_chain(a, V, b, 13), k_single(a, V, b, 13)
                for j in range(b + 1, 17):
                    t = age >= H[j] + 13
                    if t.sum() < 500:
                        continue
                    truth, level = (V[t, j] - V[t, b]).mean(), V[t, j].mean()
                    x = np.log(H[j] / H[b])
                    obs = np.maximum.accumulate([V[a >= H[i] + 13, i].mean() for i in range(b + 1)])
                    sl, ic = np.polyfit(H[:b + 1], obs, 1)
                    prod = max(np.maximum(0, ic + sl * H[b + 1:j + 1]).max(), obs[-1]) - lvl0
                    row = {"segment": s, "dropped": drop, "back": back, "start": int(H[b]), "target": int(H[j]), "lead": int(H[j] - H[b]), "true_growth": truth,
                           "e_flat": -truth, "e_log": kc * x - truth, "e_log_single_group": ks * x - truth, "e_production": prod - truth, "lv_flat": lvl0 - level, "lv_log": lvl0 + kc * x - level}
                    for m in "AB":
                        q0, q1 = OKREF.get((m, s, int(H[b]))), OKREF.get((m, s, int(H[j])))
                        row[f"e_{m}"] = q1 - q0 - truth if q0 is not None and q1 is not None else None
                    out.append(row)
    t = save("backtest", out)
    rm = lambda c: (pl.col(c) ** 2).mean().sqrt().round(2).alias(c)
    cols = ["e_flat", "e_log", "e_log_single_group", "e_A", "e_B", "lv_flat", "lv_log"]
    print("RMSE by segment"); print(t.group_by("segment", "dropped", maintain_order=True).agg(pl.len(), *[rm(c) for c in cols]))
    f = t.filter(pl.col("dropped").is_null())
    print("all 37: production mean error", f["e_production"].mean(), "flat", f["e_flat"].mean())
    print("dune without D210 target"); print(f.filter((pl.col("segment") == "dune") & (pl.col("target") != 210)).select(pl.len(), *[rm(c) for c in cols]))
    print("aurora/dune by lead"); print(f.filter(pl.col("segment").is_in(["aurora", "dune"])).group_by("segment", "lead", maintain_order=True).agg(pl.len().alias("tests"), pl.col("start").sort(), pl.col("target").sort(), rm("e_log"), rm("e_log_single_group"), rm("e_A"), rm("e_flat")).sort("segment", "lead"))


def cohorts():
    out = []
    for s in ("aurora", "borealis", "cobalt", "dune"):
        age, V, uid = D[s]
        last = max(h for h in H if (age >= h).sum() >= 500)
        ch = V[age >= 7, 0].mean()
        for j, h in enumerate(H):
            if h > last:
                break
            if j:
                ch += (V[age >= h, j] - V[age >= h, j - 1]).mean()
            off = V[age >= h, j].mean()
            fx = V[age >= last, j].mean()
            out.append({"segment": s, "horizon": int(h), "official": off, "chained": ch, "fixed_last_cohort": fx, "users_in_step": int((age >= h).sum()), "users_fixed": int((age >= last).sum())})
    t = save("cohorts", out)
    print(t.filter((pl.col("segment") == "aurora") & (pl.col("horizon") >= 60)))
    age, V, _ = D["aurora"]
    for lo, hi in ((120, 150), (150, 180), (180, 999)):
        v = V[(age >= lo) & (age < hi), IX[120]]
        print(f"aurora aged {lo}-{hi - 1}: n {len(v)}, D120 mean {v.mean():.1f}, without top {no_top(v):.1f}")
    print("aurora oldest", age.max(), "| settled at D180", (age >= 193).sum())
    # interval for official - chained at D120 and D180, resampling users
    for h in (120, 180):
        J, n, res = IX[h], len(age), []
        for _ in range(1000):
            i = rng.integers(0, n, n); a, v = age[i], V[i]
            c = v[a >= 7, 0].mean() + sum((v[a >= H[q], q] - v[a >= H[q], q - 1]).mean() for q in range(1, J + 1))
            res.append(v[a >= h, J].mean() - c)
        print(f"aurora D{h} official - chained 90%:", np.quantile(res, [.05, .95]).round(1))


def dune():
    age, V, uid = D["dune"]
    b, out = IX[210], []
    g = V[age >= 210, b] - V[age >= 210, IX[180]]
    i = np.abs(g).argmax()
    print("dune D180-D210 step", g.mean().round(2), "largest", uid[age >= 210][i], g[i], "without", np.delete(g, i).mean().round(2), "| D210 without user_07420", V[(age >= 210) & (uid != "user_07420"), b].mean().round(2), "age", age[uid == "user_07420"])
    for h in (240, 270, 300, 330, 360):
        for lag in (0, 13):
            m = age >= h + lag
            c = V[m, IX[h]] - V[m, b]
            lo, hi = boot(c)
            out.append({"to": h, "lag": lag, "n": int(m.sum()), "changed": int((c != 0).sum()), "own_mean": V[m, IX[h]].mean(), "their_D210": V[m, b].mean(), "change": c.mean(), "lo90": lo, "hi90": hi,
                        "without_largest": np.delete(c, np.abs(c).argmax()).mean(), "log_implies": k_single(age, V, b) * np.log(h / 210)})
    print(save("dune_paired", out))


def refresh():
    """Days until the project's own 500-user rule reaches the next horizon, from today's ages alone, and what that group already averages."""
    out = []
    for s in ("aurora", "borealis", "cobalt", "dune"):
        age, V, _ = D[s]
        last = int(max(h for h in H if (age >= h).sum() >= 500))
        for h in [int(x) for x in H if x > last]:
            a = np.sort(age)[::-1]
            cut = a[499]
            g = age >= cut
            wait = h - cut
            out.append({"segment": s, "next_horizon": h, "users_now": int((age >= h).sum()), "days_until_500": int(wait), "users_then": int(g.sum()),
                        "their_mean_at_last_supported": V[g, IX[last]].mean() if cut >= last else None, "all_mean_at_last_supported": V[age >= last, IX[last]].mean(), "last_supported": last,
                        "planning_estimate": R[(s, h)]["recommended"]})
    print(save("refresh", out))


def reference():
    rows = []
    for s in ("aurora", "dune", "borealis", "cobalt", "ember", "fjord", "grove", "harbor"):
        for m in "AB":
            hs = [h for (a, b, h) in OKREF if a == m and b == s]
            below = ref.filter((pl.col("market") == m) & (pl.col("segment") == f"segment_{s}") & (pl.col("value_type") == "observed") & (pl.col("ftd_count") < 500)).height
            rows.append({"segment": s, "market": m, "last_supported": max(hs) if hs else None, "supported_cells": len(hs), "observed_under_500": below})
    print(save("reference", rows))
    bad = [(r["segment"], r["horizon"], m) for r in rec.to_dicts() for m in "AB" if (r[f"ref_{m}"] is not None) != ((m, r["segment"], r["horizon"]) in OKREF)]
    print("table shows a reference value where none is supported, or the reverse:", bad)
    for h in (180, 210, 240):
        print(h, ref.filter((pl.col("segment") == "segment_aurora") & (pl.col("horizon_days") == h)).select("market", "ftd_count", "vtd", "value_type").rows())


def behaviour():
    a_, b_, t_ = [], [], []
    for s in SEG[:4]:
        age, V, _ = D[s]
        x = V[age >= 133]
        a_.append((np.diff(x[:, 3 - 3:4], axis=1) != 0).sum(1)); b_.append(np.abs(np.diff(x[:, 0:4], axis=1)).sum(1)); t_.append(np.diff(x[:, 3:9], axis=1))
    c, mv, later = np.concatenate(a_), np.concatenate(b_), np.concatenate(t_)
    for k in range(4):
        print(f"early changes {k}: users {(c == k).sum()}, later change {100 * (later[c == k] != 0).any(1).mean():.0f}%")
    tot = np.abs(later).sum(1)
    order = np.argsort(-mv); top = order[:int(round(.12 * len(mv)))]
    print(f"top 12% by early movement, pooled: {100 * tot[top].sum() / tot.sum():.0f}% of later movement")


def scenario():
    rows = [{"segment": r["segment"], "horizon": r["horizon"], "status": r["status"], "low": r["range_low"], "high": r["range_high"], "width": r["range_high"] - r["range_low"],
             "contains_zero": r["range_low"] < 0 < r["range_high"]} for r in rec.to_dicts() if r["range_low"] is not None]
    t = save("ranges", rows)
    print(t.group_by("status", maintain_order=True).agg(pl.len(), pl.col("width").median().alias("median_width"), pl.col("width").max().alias("max_width"), pl.col("contains_zero").sum()))
    print(t.filter(pl.col("status") == "Scenario range").group_by("segment", maintain_order=True).agg(pl.len(), pl.col("low").min(), pl.col("high").max(), pl.col("width").min().alias("narrowest"), pl.col("contains_zero").sum()))


def dune_known():
    """What is already recorded for the 643 users behind dune's D210 mean, and for the first 500 to reach each later horizon."""
    age, V, uid = D["dune"]
    b, m = IX[210], age >= 210
    rise = k_single(age, V, b)
    first = age >= np.sort(age)[::-1][499]
    out = []
    at240 = np.array([V[i, max((j for j in range(17) if H[j] <= min(age[i], 240)), default=0)] for i in range(len(age))])[first].mean()
    for h in (240, 270, 300, 330):
        known = np.array([V[i, max((j for j in range(17) if H[j] <= min(age[i], h)), default=0)] for i in range(len(age))])
        rest = m & (age < h)
        est = R[("dune", h)]["recommended"]
        out.append({"horizon": h, "planning": est, "users_643_latest_recorded_mean": known[m].mean(), "already_reached": int((age >= h).sum()),
                    "gain_needed_per_remaining_user": (est - known[m].mean()) * m.sum() / rest.sum(), "log_gain_D210_to_target": rise * np.log(h / 210),
                    "first_500_latest_recorded_mean": known[first].mean(), "first_500_with_log_growth_from_D240": at240 + rise * np.log(h / 240)})
    print(save("dune_known", out))
    g = V[age >= 240, IX[240]] - V[age >= 240, b]
    print("largest D210-D240 loss", uid[age >= 240][g.argmin()], g.min(), "| ever beyond 5,000 while mature:",
          {s: int(sum(np.abs(v[H <= a]).max(initial=0) > 5000 for a, v in zip(D[s][0], D[s][1]))) for s in SEG})


def production_parts():
    """Splits the production method's backtest error into the running maximum and the line; the straight line alone is the 'linear' candidate."""
    out = []
    for drop in (None, "user_04812"):
        for s in SEG[:4]:
            now, V, uid = D[s]
            now, V = now[uid != drop], V[uid != drop]
            for back in (30, 60, 90, 120):
                a = now - back
                b = int(np.flatnonzero(np.array([(a >= h + 13).sum() for h in H]) < 500)[0]) - 1
                if b < 3:
                    continue
                mean = np.array([V[a >= H[i] + 13, i].mean() for i in range(b + 1)])
                top = np.maximum.accumulate(mean)
                sl, ic = np.polyfit(H[:b + 1], top, 1)
                for j in range(b + 1, 17):
                    t = now >= H[j] + 13
                    if t.sum() < 500:
                        continue
                    truth = (V[t, j] - V[t, b]).mean()
                    p = max(top[-1], ic + sl * H[j])
                    out.append({"segment": s, "dropped": drop, "start": int(H[b]), "target": int(H[j]), "production_error": p - mean[-1] - truth, "from_running_max": top[-1] - mean[-1],
                                "rest": p - top[-1] - truth, "straight_line_alone": k_chain(a, V, b, 13) * np.log(H[b] / 7) / (H[b] - 7) * (H[j] - H[b]) - truth})
    t = save("production_parts", out)
    c = pl.exclude("segment", "dropped", "start", "target").mean()
    print(t.group_by("dropped", maintain_order=True).agg(pl.len(), c)); print(t.group_by("dropped", "segment", maintain_order=True).agg(c))


def placebo():
    """Market A growth borrowed from each segment, scored on the same backtest tests."""
    t = pl.read_csv(ROOT / "results/review_c_backtest.csv", infer_schema_length=None).filter(pl.col("dropped").is_null())
    for s in ("aurora", "dune"):
        for src in ("aurora", "dune", "borealis", "ember"):
            e = [OKREF[("A", src, r["target"])] - OKREF[("A", src, r["start"])] - r["true_growth"] for r in t.filter(pl.col("segment") == s).to_dicts()]
            print(f"target {s}, Market A growth from {src}: RMSE {np.sqrt(np.mean(np.square(e))):.2f}")


if __name__ == "__main__":
    import sys
    pl.Config(tbl_cols=30, tbl_width_chars=260, tbl_rows=60, float_precision=2)
    for name in sys.argv[1:] or ["cells", "planning", "backtest", "cohorts", "dune", "refresh", "dune_known", "production_parts", "placebo", "reference", "behaviour", "scenario"]:
        print(f"\n===== {name}"); globals()[name]()
