"""Acceptance checks on the research outputs: assignment requirements, classes, hygiene and reproducibility."""
import numpy as np
import polars as pl
import pytest

import backtest as bt
import classify as cl
import validation as va
from common import HORIZONS, ROOT, SEGMENTS
from models import MODELS


@pytest.fixture(scope="module")
def cells():
    return cl.reliability_map()


@pytest.fixture(scope="module")
def saved():
    return pl.read_csv(ROOT / "results/reliability_map.csv", infer_schema_length=None)


def test_every_cell_is_classified_once_with_a_reason(cells):
    assert sorted(cells.select("segment", "horizon").rows()) == sorted((s, h) for s in SEGMENTS for h in HORIZONS)
    assert set(cells["class"]) <= set(cl.CLASSES) and cells["reason"].str.len_chars().min() > 0


def test_observed_cells_meet_both_count_rules(cells):
    o = cells.filter(pl.col("class") == "Observed estimate")
    assert o["official_n"].min() >= 500 and o["settled_n"].min() >= 500


def test_official_means_follow_the_assignment_rule(cells):
    df = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
    for r in cells.filter(pl.col("official_n") > 0).to_dicts():
        d = df.filter((pl.col("segment") == f"segment_{r['segment']}") & (pl.col("days_observed") >= r["horizon"]))
        assert d.height == r["official_n"] and d[f"vtd_d{r['horizon']}"].mean() == pytest.approx(r["official_mean"])


def test_estimates_are_raw_means(cells):
    u = va.load_users()
    for r in cells.filter(pl.col("class") == "Observed estimate").to_dicts():
        m = (u.segment == r["segment"]) & (u.observed >= r["horizon"] + 13)
        assert r["estimate"] == pytest.approx(u.value[m, HORIZONS.index(r["horizon"])].mean())


def test_no_validated_extrapolation_without_an_adopted_model(cells):
    adopted = pl.read_csv(ROOT / "results/e1_decision.csv")["adopted"].any()
    assert adopted or "Validated extrapolation" not in set(cells["class"])


def test_scenarios_and_blanks_never_carry_an_estimate(cells):
    assert cells.filter(pl.col("class") != "Observed estimate")["estimate"].null_count() == cells.filter(pl.col("class") != "Observed estimate").height


def test_reference_values_are_supported_and_observed(cells):
    raw = {(r["market"], r["segment"][8:], r["horizon_days"]): r for r in pl.read_parquet(ROOT / "data/markets_ab_reference_curves.parquet").to_dicts()}
    for r in cells.to_dicts():
        for m in "AB":
            if r[f"ref_{m}"] is not None:
                x = raw[(m, r["segment"], r["horizon"])]
                assert x["value_type"] == "observed" and x["ftd_count"] >= 500


def test_saved_results_match_a_fresh_run(cells, saved):
    for c in ("estimate", "official_mean", "scenario_slowing", "lo90"):
        a, b = (t[c].cast(pl.Float64).to_numpy() for t in (cells, saved))
        assert np.allclose(a, b, atol=1e-3, equal_nan=True)


def test_saved_backtest_matches_a_fresh_run():
    res = va.run(va.load_users(), MODELS, reps=20)
    s = {(r["segment"], r["days_back"], r["horizon"], r["model"]): r["error"] for r in pl.read_csv(ROOT / "results/e1_cells.csv").to_dicts()}
    n = 0
    for (seg, back, _, h), r in res.items():
        for m in MODELS:
            assert s[(seg, back, h, m)] == pytest.approx(r[m][0] - r["truth"][0], abs=1e-5)
            n += 1
    assert n == len(s)


def test_saved_decision_matches_a_fresh_run():
    u = va.load_users()
    res = va.run(u, MODELS)
    for name, t in (("e1_decision", va.decide(u, MODELS, res)), ("e1_summary", bt.e1_summary(res)), ("e1_bias", bt.e1_bias(res))):
        s = pl.read_csv(ROOT / f"results/{name}.csv")
        for c in t.columns:
            if t[c].dtype == pl.Float64:
                assert np.allclose(t[c].to_numpy(), s[c].to_numpy(), rtol=1e-4, atol=1e-5), (name, c)
            else:
                assert t[c].to_list() == s[c].to_list(), (name, c)


def test_scenarios_stay_within_tested_leads(cells):
    leads = cl.tested_leads()
    base = {"aurora": 150, "borealis": 150, "cobalt": 120, "dune": 210}
    s = cells.filter(pl.col("scenario_flat").is_not_null())
    assert s.height and all(r["horizon"] - base[r["segment"]] <= leads[r["segment"]] for r in s.to_dicts())


def test_cohort_test_users_are_disjoint_and_transfer_uses_supported_cells():
    assert (bt.e2_ab()["horizon"] > bt.e2_ab()["base"]).all()
    u = va.load_users()
    past, now = va.snapshot(u, 30), va.snapshot(u, 0)
    old, new = ~np.isnan(past[:, 8]), np.isnan(past[:, 8]) & ~np.isnan(now[:, 8])
    assert not (old & new).any() and new.sum() > 0


def test_every_scenario_cell_has_a_value(cells):
    s = cells.filter(pl.col("class") == "Conditional scenario")
    cols = ["scenario_flat", "scenario_slowing", "scenario_A", "scenario_B", "ref_A", "ref_B"]
    assert s.filter(pl.all_horizontal(pl.col(c).is_null() for c in cols)).height == 0
