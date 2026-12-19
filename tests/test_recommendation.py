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


def test_no_value_is_recommended_beyond_the_data(t):
    """Final review: no model passed the frozen rules, so nothing unobserved carries a recommended value."""
    assert (t["recommended"].is_not_null() == (t["status"] == rc.STATUS[0])).all()
    assert t.filter(pl.col("recommended").is_not_null())["official_n"].min() >= 500


def test_growth_cases_use_the_backtested_rate(t):
    """The slowing case must use chained steps, the rate that models.py tested, not a different estimator."""
    for s, b in (("aurora", 180), ("dune", 210)):
        d = raw(s)
        g = sum((m[f"vtd_d{h}"] - m[f"vtd_d{p}"]).mean() for p, h in zip(HORIZONS, HORIZONS[1:]) if h <= b for m in [d.filter(pl.col("days_observed") >= h)])
        r = t.filter((pl.col("segment") == s) & (pl.col("horizon") == b + 30)).row(0, named=True)
        assert r["if_slowing"] - r["if_flat"] == pytest.approx(g * np.log((b + 30) / b) / np.log(b / 7))


def test_scenario_cases_include_every_supported_reference(t):
    for r in t.filter(pl.col("status") == rc.STATUS[3]).to_dicts():
        for c in ("if_flat", "if_slowing", "if_straight", "if_grows_like_A", "if_grows_like_B"):
            if r[c] is not None and r["segment"] in rc.LEAD:
                assert r["case_low"] - 1e-9 <= r[c] <= r["case_high"] + 1e-9


def test_tolerance_uses_distance_from_the_recommended_value(t):
    o = t.filter(pl.col("status") == rc.STATUS[0])
    far = [max(r["range_high"] - r["recommended"], r["recommended"] - r["range_low"]) for r in o.to_dicts()]
    for r in rc.tolerance(t).to_dicts():
        assert r["farthest_end_within"] == sum(x <= r["tolerance_vtd"] for x in far)


def test_removing_a_reference_curve_does_not_crash(monkeypatch):
    real = rc.load_ref
    monkeypatch.setattr(rc, "load_ref", lambda: real().filter(pl.col("segment") != "fjord"))
    assert rc.recommend().height == 136


def test_usable_values_are_the_official_mean(t):
    o = t.filter(pl.col("status") == rc.STATUS[0])
    assert (o["recommended"] == o["official_mean"]).all() and not o["one_user_flips_sign"].any()


def test_every_range_is_labelled_and_ordered(t):
    has = t["recommended"].is_not_null()
    assert ((t["status"] == rc.STATUS[4]) == t["range_low"].is_null()).all() and (t["range_type"].is_null() == t["range_low"].is_null()).all()
    r = t.filter(pl.col("range_low").is_not_null())
    assert (r["range_low"] <= r["range_high"]).all()
    v = t.filter(has)
    assert ((v["range_low"] <= v["recommended"]) & (v["recommended"] <= v["range_high"])).all()


def test_ranges_include_sampling_error(t):
    for r in t.filter(pl.col("range_low").is_not_null() & pl.col("lo90").is_not_null() & (pl.col("status") == rc.STATUS[3])).to_dicts():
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
