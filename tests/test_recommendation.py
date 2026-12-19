"""Acceptance checks on the 136-cell recommendation, recomputed from the raw file where possible."""
import numpy as np
import polars as pl
import pytest

import recommend as rc
from common import HORIZONS, ROOT, SEGMENTS


@pytest.fixture(scope="module")
def t():
    return rc.recommend()


def raw(s):
    return pl.read_parquet(ROOT / "data/market_c_user_level.parquet").filter(pl.col("segment") == f"segment_{s}")


def test_all_136_cells_once_with_status_and_reason(t):
    assert t.select("segment", "horizon").rows() == [(s, h) for s in SEGMENTS for h in HORIZONS]
    assert set(t["status"]) <= set(rc.STATUS) and t["reason"].null_count() == 0


def test_official_values_use_the_assignment_rule_and_keep_every_user(t):
    for r in t.to_dicts():
        d = raw(r["segment"]).filter(pl.col("days_observed") >= r["horizon"])
        assert r["official_n"] == d.height and r["meets_500"] == (d.height >= 500)
        if d.height:
            assert r["official_mean"] == pytest.approx(d[f"vtd_d{r['horizon']}"].mean())


def test_supported_cells_are_observed_and_only_those(t):
    assert t["meets_500"].sum() == 43
    assert (t["status"].is_in(rc.STATUS[:2]) == t["meets_500"]).all()
    assert t.filter(pl.col("status") == rc.STATUS[2])["official_n"].is_between(100, 499).all()


def test_planning_estimates_stay_within_the_tested_lead(t):
    tested = dict(pl.read_csv(ROOT / "results/e1_cells.csv").group_by("segment").agg(pl.col("lead").max()).rows())
    last = dict(t.filter(pl.col("meets_500")).group_by("segment").agg(pl.col("horizon").max()).rows())
    for r in t.filter(pl.col("status") == rc.STATUS[3]).to_dicts():
        assert r["horizon"] - last[r["segment"]] <= tested[r["segment"]] and r["if_grows_like_A"] is not None


def test_usable_values_are_the_official_mean(t):
    o = t.filter(pl.col("status") == rc.STATUS[0])
    assert (o["recommended"] == o["official_mean"]).all() and not o["one_user_flips_sign"].any()


def test_only_observed_and_planning_cells_carry_a_recommended_value(t):
    has = t["recommended"].is_not_null()
    assert (has == t["status"].is_in([rc.STATUS[0], rc.STATUS[3]])).all()
    assert ((t["status"] == rc.STATUS[5]) == t["range_low"].is_null()).all() and (t["range_type"].is_null() == t["range_low"].is_null()).all()
    r = t.filter(pl.col("range_low").is_not_null())
    assert (r["range_low"] <= r["range_high"]).all()
    v = t.filter(has)
    assert ((v["range_low"] <= v["recommended"]) & (v["recommended"] <= v["range_high"])).all()


def test_ranges_include_sampling_error(t):
    for r in t.filter(pl.col("range_low").is_not_null() & pl.col("lo90").is_not_null() & (pl.col("status") == rc.STATUS[4])).to_dicts():
        assert r["range_low"] <= r["lo90"] and r["range_high"] >= r["hi90"], (r["segment"], r["horizon"])


def test_nothing_is_called_validated(t):
    assert not any("validated" in (x or "").lower().replace("not validated", "") for c in ("status", "method", "reason") for x in t[c])


def test_immature_values_have_no_influence(t, monkeypatch):
    real = pl.read_parquet
    def poisoned(p, *a, **k):
        d = real(p, *a, **k)
        return d.with_columns([pl.when(pl.col("days_observed") >= h).then(pl.col(f"vtd_d{h}")).otherwise(1e9).alias(f"vtd_d{h}") for h in HORIZONS]) if "market_c" in str(p) else d
    monkeypatch.setattr(pl, "read_parquet", poisoned)
    assert rc.recommend().equals(t)


def test_unsupported_references_have_no_influence(t, monkeypatch):
    real = pl.read_parquet
    def poisoned(p, *a, **k):
        d = real(p, *a, **k)
        ok = (pl.col("value_type") == "observed") & (pl.col("ftd_count") >= 500)
        return d.with_columns(pl.when(ok.fill_null(False)).then(pl.col("vtd")).otherwise(1e9).alias("vtd")) if "markets_ab" in str(p) else d
    monkeypatch.setattr(pl, "read_parquet", poisoned)
    assert rc.recommend().equals(t)


def test_production_baseline_matches_the_independent_audit(t):
    a = pl.read_csv(ROOT / "results/audit_production.csv", infer_schema_length=None).with_columns(pl.col("segment").str.strip_prefix("segment_"))
    j = t.join(a.select("segment", "horizon", "step5_final_max"), on=["segment", "horizon"]).filter(pl.col("production_baseline").is_not_null())
    assert j.height == 68 and np.allclose(j["production_baseline"], j["step5_final_max"])


def test_saved_table_matches_a_fresh_run(t):
    s = pl.read_csv(ROOT / "results/recommendation.csv", infer_schema_length=None)
    assert (s["status"] == t["status"]).all()
    for c in ("recommended", "range_low", "range_high", "official_mean"):
        assert np.allclose(s[c].cast(pl.Float64).to_numpy(), t[c].cast(pl.Float64).to_numpy(), atol=1e-3, equal_nan=True)
