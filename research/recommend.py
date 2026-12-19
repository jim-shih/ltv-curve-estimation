"""Recommendation for all 136 cells on the assignment's maturity rule. Planning estimates are conditional, not validated forecasts."""
import numpy as np
import polars as pl

from common import HORIZONS, ROOT, SEED, SEGMENTS, THRESHOLD, load_ref

H = np.array(HORIZONS)
FLOOR = 100            # fewest users whose mean may inform a scenario (existing protocol floor)
WHOLE = .95            # share of a small segment that must be mature to report its mean as low-support history; says nothing about future users
LEAD = {"aurora": 100, "dune": 120}   # longest lead backtested (protocol section 10)
STATUS = ["Observed", "Observed, one user sets the sign", "Observed, low support", "Planning estimate", "Scenario range", "Unavailable"]
RANGE = ["90% bootstrap interval"] * 3 + ["Sensitivity range", "Scenario range", None]


def without_top(v):
    return float(np.delete(v, np.abs(v - v.mean()).argmax()).mean())


def production(mean, n):
    """The brief's five steps on official means. Needs four supported points."""
    k = int((n >= THRESHOLD).sum())
    if k < 4:
        return [None] * len(H)
    obs = np.maximum.accumulate(mean[:k])
    slope, cut = np.polyfit(H[:k], obs, 1)
    return np.maximum.accumulate(np.r_[obs, np.maximum(0, cut + slope * H[k:])]).tolist()


def recommend(reps: int = 2000) -> pl.DataFrame:
    df = pl.read_parquet(ROOT / "data/market_c_user_level.parquet").with_columns(pl.col("segment").str.strip_prefix("segment_"))
    ref = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in load_ref().filter(pl.col("supported")).to_dicts()}
    rng, rows = np.random.default_rng(SEED), []
    for s in SEGMENTS:
        d = df.filter(pl.col("segment") == s)
        age, V = d["days_observed"].to_numpy(), np.stack([d[f"vtd_d{h}"].to_numpy() for h in H], 1)
        cell = [V[age >= h, j] for j, h in enumerate(H)]
        n = np.array([len(v) for v in cell])
        mean = np.array([v.mean() if len(v) else np.nan for v in cell])
        sup = int((n >= THRESHOLD).sum()) - 1                          # last horizon with 500 users, -1 if none
        a = sup if sup >= 0 else int((n >= FLOOR).sum()) - 1           # starting horizon for scenarios
        prod = production(mean, n)
        if a >= 0:
            x = V[age >= H[a]]
            k = float((x[:, a] - x[:, 0]).mean() / np.log(H[a] / H[0]))  # slowing growth: D7 to start, same users
            anchors = [mean[a], without_top(cell[a])]
            if (age >= H[a] + 13).sum() >= FLOOR:
                anchors.append(float(V[age >= H[a] + 13, a].mean()))
        for j, h in enumerate(HORIZONS):
            v, A, B = cell[j], ref.get(("A", s, h)), ref.get(("B", s, h))
            st = V[age >= h + 13, j]
            r = {"segment": s, "horizon": h, "status": None, "recommended": None, "range_low": None, "range_high": None, "range_type": None, "method": None, "reason": None,
                 "official_n": int(n[j]), "official_mean": float(mean[j]) if n[j] else None, "lo90": None, "hi90": None, "meets_500": bool(n[j] >= THRESHOLD),
                 "settled_n": len(st), "settled_mean": float(st.mean()) if len(st) else None,
                 "same_user_steps": None, "mean_without_top_user": without_top(v) if n[j] > 1 else None, "one_user_flips_sign": None, "top_user_variance_share": None,
                 "ref_A": A, "ref_B": B, "if_flat": None, "if_slowing": None, "if_straight": None, "if_grows_like_A": None, "if_grows_like_B": None, "production_baseline": prod[j]}
            if n[j] >= FLOOR:
                q = (v - v.mean()) ** 2
                m = np.concatenate([v[rng.integers(0, len(v), (100, len(v)))].mean(1) for _ in range(reps // 100)])
                r |= {"lo90": float(np.quantile(m, .05)), "hi90": float(np.quantile(m, .95)), "top_user_variance_share": float(q.max() / q.sum()),
                      "one_user_flips_sign": bool(r["mean_without_top_user"] * mean[j] < 0)}
                r["same_user_steps"] = float(mean[0] + sum((V[age >= H[i], i] - V[age >= H[i], i - 1]).mean() for i in range(1, j + 1)))
            g = {}
            if a >= 0 and j > a:
                g = {m: ref[(m, s, h)] - ref[(m, s, HORIZONS[a])] for m in "AB" if (m, s, h) in ref and (m, s, HORIZONS[a]) in ref}
                r |= {"if_flat": float(mean[a])}
                if s in LEAD:      # elsewhere one user sets the starting level or its growth
                    r |= {"if_slowing": float(mean[a] + k * np.log(h / H[a])),
                          "if_straight": float(mean[a] + k * np.log(H[a] / H[0]) * (h - H[a]) / (H[a] - H[0]))}
                r |= {"if_grows_like_A": mean[a] + g["A"] if "A" in g else None, "if_grows_like_B": mean[a] + g["B"] if "B" in g else None}
            def around(points):
                """Widest span of the cases, this cell's own interval, and the starting interval plus the largest growth."""
                base = rows[-(j - a)] if a >= 0 and j > a else r
                rise = max([0, *g.values(), (r["if_straight"] - mean[a]) if r["if_straight"] is not None else 0])
                lo, hi = [*points, base["lo90"], r["lo90"]], [*points, base["hi90"] + rise, r["hi90"]]
                return {"range_low": float(min(x for x in lo if x is not None)), "range_high": float(max(x for x in hi if x is not None))}
            lead, start = int(h - H[a]) if a >= 0 else None, f"D{H[a]}"
            own = n[j] >= FLOOR
            if n[j] >= THRESHOLD:
                r["method"] = "Market C mean of mature users"
                if r["one_user_flips_sign"]:
                    r |= {"status": 1, "range_low": r["lo90"], "range_high": r["hi90"], "reason": f"Official value {mean[j]:.1f}, but {r['mean_without_top_user']:.1f} without one user"}
                else:
                    r |= {"status": 0, "recommended": float(mean[j]), "range_low": r["lo90"], "range_high": r["hi90"], "reason": "At least 500 users, and no single user sets the sign"}
            elif s in LEAD and "A" in g and lead <= LEAD[s]:
                up = max(g["A"], r["if_slowing"] - mean[a])
                r |= {"status": 3, "recommended": r["if_slowing"], "range_low": rows[-(j - a)]["lo90"], "range_high": rows[-(j - a)]["hi90"] + up,
                      "method": f"Official {start} mean plus slowing growth from Market C's own history; Market A as a check",
                      "reason": f"{lead} days past support" + (f"; {n[j]} of its oldest users reach this horizon" if own else "; no Market C user has reached this horizon") + "; slowing growth did not pass the frozen validation rules"}
            elif s in LEAD and (lead <= LEAD[s] or g):
                r |= {"status": 4, **around([r["if_flat"], r["if_straight"]] + [mean[a] + x for x in g.values()]), "method": "No growth to the steepest supported growth, with sampling error",
                      "reason": f"{lead} days past support, beyond the tested {LEAD[s]}" if lead > LEAD[s] else "Within the tested lead, but nothing at this horizon to check it against"}
            elif sup < 0 and own and n[j] >= WHOLE * len(age) and not r["one_user_flips_sign"]:
                r |= {"status": 2, "range_low": r["lo90"], "range_high": r["hi90"], "method": "Market C mean of mature users",
                      "reason": f"History of {n[j]} users, below the 500 required for support; not a guide to future users"}
            elif s == "fjord" and h == 360:
                r |= {"status": 5, "reason": "Market B, the only reference, jumps from 67.96 to 147.19 at this horizon on 549 users"}
            elif a >= 0 and s not in LEAD and (A is not None or B is not None or (own and sup >= 0)):
                if j <= a:
                    span = [mean[j]]
                else:
                    span = anchors + [max(anchors) + x for x in g.values()] + ([mean[j]] if own else [])
                span += [x for x in (A, B) if x is not None and sup < 0]
                r |= {"status": 4, **around(span), "method": "Span of Market C levels and Market A/B evidence, with sampling error",
                      "reason": f"One user sets the sign at {start}" if sup >= 0 else "Too few Market C users, and the reference can't be tested"}
            else:
                have = f"{n[j]} mature users"
                r |= {"status": 5, "reason": {"aurora": f"{lead} days past support, beyond the tested 100; Market A and B are extrapolated here",
                                              "borealis": f"{have}; start level undetermined; Market A is extrapolated here",
                                              "cobalt": f"{have}; start level undetermined; Market A is extrapolated after D60",
                                              "grove": f"{have} of 71; Market A never exceeds 113 users",
                                              "harbor": f"{have} of 19" + ("; Market B is supported but can't be tied to Market C's level" if B is not None else "; no supported reference")}[s]}
            r["range_type"] = RANGE[r["status"]]
            r["status"] = STATUS[r["status"]]
            rows.append(r)
    return pl.DataFrame(rows, infer_schema_length=None)


def tolerance(t: pl.DataFrame) -> pl.DataFrame:
    """Recommended cells whose half-range fits; observed cells must also fit the one-user effect. No tolerance is chosen."""
    o = t.with_columns(half=(pl.col("range_high") - pl.col("range_low")) / 2, shift=(pl.col("official_mean") - pl.col("mean_without_top_user")).abs())
    obs, con = (o.filter(pl.col("status") == s) for s in (STATUS[0], STATUS[3]))
    return pl.DataFrame([{"tolerance_vtd": c, "observed": obs.filter((pl.col("half") <= c) & (pl.col("shift") <= c)).height,
                          "planning": con.filter(pl.col("half") <= c).height} for c in (2, 5, 10, 15, 20, 30)])


if __name__ == "__main__":
    t = recommend()
    t.write_csv(ROOT / "results/recommendation.csv", float_precision=4)
    tolerance(t).write_csv(ROOT / "results/recommendation_tolerance.csv")
    print(t["status"].value_counts(sort=True))
