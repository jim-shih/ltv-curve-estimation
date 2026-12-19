"""Independent audit (Agent A). Built from the brief, the dictionary and data/*.parquet only."""
from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
H = [7, 14, 20, 30, 40, 50, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360]
THRESHOLD, MIN_POINTS = 500, 4


def pava(y, w):
    """Weighted isotonic regression: the alternative reading of step 2."""
    blocks = []
    for v, k in zip(y, w):
        blocks.append([v, k, 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            v2, k2, n2 = blocks.pop()
            v1, k1, n1 = blocks.pop()
            blocks.append([(v1 * k1 + v2 * k2) / (k1 + k2), k1 + k2, n1 + n2])
    return np.array([v for v, _, n in blocks for _ in range(n)])


def official(users):
    rows = []
    for seg in sorted(users["segment"].unique()):
        g = users.filter(pl.col("segment") == seg)
        for h in H:
            v = g.filter(pl.col("days_observed") >= h)[f"vtd_d{h}"].to_numpy()
            n, m = len(v), v.mean() if len(v) else None
            far = int(np.argmax(np.abs(v - m))) if n else None
            rows.append({
                "segment": seg, "horizon": h, "official_n": n, "official_mean": m,
                "meets_500": n >= THRESHOLD, "n_negative": int((v < 0).sum()),
                "furthest_user_value": v[far] if n else None,
                "mean_without_furthest": np.delete(v, far).mean() if n > 1 else None,
            })
    return pl.DataFrame(rows, infer_schema_length=None)


def production(off):
    out = []
    for (seg,), g in off.group_by("segment", maintain_order=True):
        n = g["official_n"].to_numpy()
        raw = g["official_mean"].to_numpy().astype(float)
        ok = n >= THRESHOLD
        hs = np.array(H, float)
        cols = {}
        for name in ("max", "iso"):
            mono, trend, floored, final = (np.full(17, np.nan) for _ in range(4))
            if ok.any():
                mono[ok] = np.maximum.accumulate(raw[ok]) if name == "max" else pava(raw[ok], n[ok])
            b = a = np.nan
            final[:] = mono
            if ok.sum() >= MIN_POINTS:
                b, a = np.polyfit(hs[ok], mono[ok], 1)
                trend[~ok] = a + b * hs[~ok]
                floored[~ok] = np.maximum(0, trend[~ok])
                final = np.maximum.accumulate(np.where(ok, mono, floored))
            cols[name] = (mono, a, b, trend, floored, final)
        for i, h in enumerate(H):
            r = {"segment": seg, "horizon": h, "official_n": int(n[i]), "step1_observed": raw[i],
                 "reliable": bool(ok[i]), "n_reliable": int(ok.sum())}
            for name, (mono, a, b, trend, floored, final) in cols.items():
                r |= {f"step2_{name}": mono[i], f"step3_intercept_{name}": a, f"step3_slope_{name}": b,
                      f"step4_trend_{name}": trend[i], f"step4_floored_{name}": floored[i],
                      f"step5_final_{name}": final[i]}
            out.append(r)
    return pl.DataFrame(out).fill_nan(None)


def check_reference(ref):
    """Reproduce the supplied extrapolated cells from supported observed cells."""
    errs = []
    for _, g in ref.sort("market", "segment", "horizon_days").group_by("market", "segment", maintain_order=True):
        t = g["value_type"].to_numpy()
        ok = (t == "observed") & (g["ftd_count"].fill_null(0).to_numpy() >= THRESHOLD)
        if not (t == "extrapolated").any():
            continue
        h, v = g["horizon_days"].to_numpy().astype(float), g["vtd"].to_numpy()
        b, a = np.polyfit(h[ok], np.maximum.accumulate(v[ok]), 1)
        mine = np.maximum.accumulate(np.where(ok, v, np.maximum(0, a + b * h)))
        errs += list(np.abs(mine - v)[t == "extrapolated"])
    return errs


if __name__ == "__main__":
    users = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
    ref = pl.read_parquet(ROOT / "data/markets_ab_reference_curves.parquet")
    assert users["user_id"].n_unique() == len(users)
    off = official(users)
    assert off.shape[0] == 136
    off.write_csv(ROOT / "results/audit_official.csv")
    prod = production(off)
    prod.write_csv(ROOT / "results/audit_production.csv")
    e = check_reference(ref)
    print(f"reference: {len(e)} extrapolated cells, max abs error {max(e):.4f}")
    with pl.Config(tbl_rows=-1, tbl_cols=-1, tbl_width_chars=220):
        print(off)
        print(prod.filter(pl.col("n_reliable") >= MIN_POINTS).select(
            "segment", "horizon", "reliable", "step1_observed", "step2_max", "step2_iso",
            "step3_slope_max", "step3_slope_iso", "step4_trend_max", "step4_trend_iso", "step5_final_max", "step5_final_iso"))
