"""Classify all 136 segment-horizon cells under the frozen rules and attach values, scenarios and diagnostics."""
import numpy as np
import polars as pl

import validation as va
from backtest import current, q
from common import HORIZONS, ROOT, load_ref
from models import MODELS, activity_beta

# Longest lead actually backtested per segment. The frozen rule says 120 days for all; tightened after independent validation.
def tested_leads() -> dict:
    t = pl.read_csv(ROOT / "results/e1_cells.csv").group_by("segment").agg(pl.col("lead").max())
    return dict(t.rows())


def coverage_ok(model: str, beta: float) -> bool:
    """Frozen rule: at least 70% synthetic coverage under every tail, at the simulated beta nearest the estimate."""
    t = pl.read_csv(ROOT / "results/harness_check.csv").filter((pl.col("model") == model) & ~pl.col("zero_growth"))
    near = min(t["beta"].unique(), key=lambda b: abs(b - beta))
    return t.filter(pl.col("beta") == near)["coverage80"].min() >= .7


CLASSES = ["Observed estimate", "Validated extrapolation", "Conditional scenario", "Unsupported estimate"]


def reliability_map(adopted: str | None = None, reps: int = 1000) -> pl.DataFrame:
    u = va.load_users()
    st, base = current(u, reps)
    x0 = va.snapshot(u, 0)
    ref = {(r["market"], r["segment"], r["horizon_days"]): r["vtd"] for r in load_ref().filter(pl.col("supported")).to_dicts()}
    leads, rows = tested_leads(), []
    validated = adopted is not None and coverage_ok(adopted, float(activity_beta(st, base)[0]))
    for s in sorted(np.unique(u.segment)):
        x, off = x0[u.segment == s], va.official_counts(u, s)
        raw = u.value[u.segment == s]
        age = u.observed[u.segment == s]
        settled = (~np.isnan(x)).sum(0)
        b, LEAD = base.get(s, -1), leads.get(s, 0)
        for j, h in enumerate(HORIZONS):
            r = {"segment": s, "horizon": h, "official_n": int(off[j]), "settled_n": int(settled[j]),
                 "official_mean": float(raw[age >= h, j].mean()) if off[j] else None, "estimate": None, "lo90": None, "hi90": None,
                 "fragile": None, "top_user_variance_share": None, "mean_without_top_user": None,
                 "scenario_flat": None, "scenario_slowing": None, "scenario_linear": None, "ref_A": ref.get(("A", s, h)), "ref_B": ref.get(("B", s, h)), "scenario_A": None, "scenario_B": None}
            has_ref = r["ref_A"] is not None or r["ref_B"] is not None
            if off[j] >= 500 and settled[j] >= 500:
                v = x[~np.isnan(x[:, j]), j]
                d2 = (v - v.mean()) ** 2
                m = st[s].mean[:, j]
                r |= {"estimate": float(m[0]), "top_user_variance_share": float(d2.max() / d2.sum()), "mean_without_top_user": float(np.delete(v, d2.argmax()).mean())}
                r["lo90"], r["hi90"] = q(m[1:], .9)
                r["fragile"] = r["top_user_variance_share"] > .25 or r["mean_without_top_user"] * r["estimate"] < 0
                cls, why = CLASSES[0], "500 users by both counts"
            elif b >= 0 and (h - HORIZONS[b] <= LEAD or has_ref):
                lvl = float(st[s].mean[0, b])
                if h - HORIZONS[b] <= LEAD:
                    r["scenario_flat"] = lvl
                    r["scenario_slowing"] = lvl + float(MODELS["activity"](st, base, s, np.array([j]))[0, 0])
                    r["scenario_linear"] = lvl + float(MODELS["linear"](st, base, s, np.array([j]))[0, 0])
                for m in "AB":
                    if ref.get((m, s, h)) is not None and ref.get((m, s, HORIZONS[b])) is not None:
                        r0, r1 = ref[(m, s, HORIZONS[b])], ref[(m, s, h)]
                        r[f"scenario_{m}"] = lvl * r1 / r0 if lvl > 0 else lvl + r1 - r0  # additive when the level is not positive (protocol section 4)
                cls = CLASSES[1] if validated and h - HORIZONS[b] <= LEAD else CLASSES[2]
                why = f"{h - HORIZONS[b]} days beyond D{HORIZONS[b]}" + ("" if h - HORIZONS[b] <= LEAD else "; A/B reference only") + (f"; meets the assignment's 500 ({off[j]}) but only {settled[j]} are settled" if off[j] >= 500 else "")
            elif b < 0 and has_ref and settled[HORIZONS.index(30)] >= 100:
                cls, why = CLASSES[2], "Market A/B curve, not a Market C estimate"
            else:
                cls = CLASSES[3]
                why = "beyond tested lead, no supported reference" if b >= 0 else f"only {settled[HORIZONS.index(30)]} settled users at D30"
            rows.append(r | {"class": cls, "reason": why})
    return pl.DataFrame(rows, infer_schema_length=None)


def uncertainty_table(reps: int = 1000) -> pl.DataFrame:
    """Separate sources of uncertainty, in VTD, at the base horizon and 60 days beyond it. They are not additive."""
    u = va.load_users()
    st, base = current(u, reps)
    x0, cells, rows = va.snapshot(u, 0), reliability_map(reps=2), []
    for s in va.MAIN:
        b = base[s]
        j = b + 2
        x = x0[u.segment == s]
        v = x[~np.isnan(x[:, b]), b]
        m = st[s].mean[:, b]
        g = {n: float(MODELS[n](st, base, s, np.array([j]))[0, 0]) for n in ("flat", "log", "activity", "sqrt", "linear")}
        paired = st[s].mean[0, 0] + st[s].inc[0, :b].sum()
        c = cells.filter((pl.col("segment") == s) & (pl.col("horizon") == HORIZONS[j])).row(0, named=True)
        refs = [c[k] for k in ("scenario_A", "scenario_B") if c[k] is not None]
        lo, hi = q(m[1:], .9)
        rows.append((s, HORIZONS[b], float(m[0]), (hi - lo) / 2, max(abs(float(np.delete(v, i).mean()) - float(m[0])) for i in np.argsort(-np.abs(v))[:10]),
                     abs(float(paired - m[0])), float(paired), HORIZONS[j], max(g.values()) - min(g.values()), max(refs) - min(refs) if len(refs) == 2 else None))
    return pl.DataFrame(rows, orient="row", schema=["segment", "base", "estimate", "sampling_half_width_90", "tail_one_user", "cohort_mature_vs_paired", "paired_estimate",
                                                    "scenario_horizon", "model_spread", "market_A_vs_B"])


def tolerance_table(cells: pl.DataFrame) -> pl.DataFrame:
    """Observed cells whose 90% interval half-width, or single-user shift, fits within each possible tolerance."""
    o = cells.filter(pl.col("class") == CLASSES[0]).with_columns(
        half=(pl.col("hi90") - pl.col("lo90")) / 2, shift=(pl.col("estimate") - pl.col("mean_without_top_user")).abs())
    return pl.DataFrame([{"tolerance_vtd": t, "sampling_only": o.filter(pl.col("half") <= t).height,
                          "sampling_and_one_user": o.filter((pl.col("half") <= t) & (pl.col("shift") <= t)).height,
                          **{s: o.filter((pl.col("segment") == s) & (pl.col("half") <= t) & (pl.col("shift") <= t)).height for s in va.MAIN}}
                         for t in (1, 2, 3, 5, 7.5, 10, 15, 20, 30, 50, 75)])


if __name__ == "__main__":
    dec = pl.read_csv(ROOT / "results/e1_decision.csv").filter(pl.col("adopted"))
    t = reliability_map(dec["model"][0] if dec.height else None)
    t.write_csv(ROOT / "results/reliability_map.csv", float_precision=4)
    uncertainty_table().write_csv(ROOT / "results/uncertainty.csv", float_precision=4)
    tolerance_table(t).write_csv(ROOT / "results/tolerance.csv")
    print(t.group_by("segment", "class").agg(pl.col("horizon").min().alias("from"), pl.col("horizon").max().alias("to"), pl.len()).sort("segment", "from"))
    print(t["class"].value_counts())
