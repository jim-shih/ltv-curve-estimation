"""Checks of the validation harness itself. None depends on which model wins."""
import numpy as np
import polars as pl
import pytest

import synthetic as sy
import validation as va
from common import HORIZONS, ROOT, load_ref
from models import MODELS, integral, production_curve

FROZEN = "9bd4ff025c22709d"


@pytest.fixture(scope="module")
def users():
    return va.load_users()


def test_rules_are_frozen():
    assert va.rules_hash() == FROZEN


def test_official_counts_match_assignment_rule(users):
    df = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
    total = 0
    for s in np.unique(users.segment):
        d = df.filter(pl.col("segment") == f"segment_{s}")
        want = [d.filter(pl.col("days_observed") >= h).height for h in HORIZONS]
        assert va.official_counts(users, s).tolist() == want
        total += sum(n >= 500 for n in want)
    assert total == 43


def test_raw_mean_keeps_every_settled_user(users):
    x = va.snapshot(users, 0)[users.segment == "borealis"]
    s = va.make_stats(x)
    m = (users.segment == "borealis") & (users.observed >= 73)
    assert s.n[0, 6] == m.sum()
    assert s.mean[0, 6] == pytest.approx(users.value[m, 6].mean())


@pytest.mark.parametrize("back", va.RULES["cutoffs_days_back"])
def test_no_lookahead(users, back):
    """Corrupting everything not yet settled at the cutoff must not change any forecast."""
    bad = users.value.copy()
    bad[(users.observed - back - va.RULES["lag_days"])[:, None] < va.H] = 1e12
    for v in (users, va.Users(users.segment, users.observed, bad)):
        st = {s: va.make_stats(va.snapshot(v, back)[v.segment == s]) for s in va.MAIN}
        base = {s: va.base_index(st[s].n[0]) for s in va.MAIN}
        got = np.concatenate([f(st, base, s, np.arange(base[s] + 1, 17)).ravel() for s in va.MAIN for f in MODELS.values()])
        if v is users:
            want = got
    assert np.array_equal(want, got)


def test_canary_leak_is_detected(users):
    """The look-ahead test would catch a real leak: without masking, corruption does change the statistics."""
    bad = users.value.copy()
    bad[(users.observed - 133)[:, None] < va.H] = 1e12
    assert not np.allclose(va.make_stats(users.value).mean, va.make_stats(bad).mean)


def test_targets_are_out_of_sample_and_supported(users):
    res = va.run(users, {"flat": MODELS["flat"]}, reps=2)
    for s, back, b, h in res:
        j = HORIZONS.index(h)
        x_now, x_then = (va.snapshot(users, k)[users.segment == s] for k in (0, back))
        assert h > b and (~np.isnan(x_now[:, j])).sum() >= 500 > (~np.isnan(x_then[:, j])).sum()


def test_production_rule_reproduces_supplied_extrapolations():
    checked = 0
    for (_, _), g in load_ref().sort("horizon_days").group_by(["market", "segment"], maintain_order=True):
        e, f = g.filter(pl.col("value_type") == "extrapolated"), g.filter(pl.col("supported"))
        if e.height:
            p = production_curve(f["horizon_days"].to_numpy().astype(float), f["vtd"].to_numpy()[None], e["horizon_days"].to_numpy())[0]
            assert np.abs(p - e["vtd"].to_numpy()).max() <= 0.02
            checked += e.height
    assert checked == 25


@pytest.mark.parametrize("beta,name", [(0.0, "linear"), (0.5, "sqrt"), (1.0, "log")])
def test_noise_free_truth_is_recovered(users, beta, name):
    """With deterministic growth of a known shape, the matching model has zero error and the others do not."""
    keep = np.isin(users.segment, va.MAIN)
    path = np.array([5 + 3 * integral(beta, 7, h) for h in va.H])
    u = va.Users(users.segment[keep], users.observed[keep], np.tile(path, (keep.sum(), 1)))
    res = va.run(u, {m: MODELS[m] for m in ("flat", "linear", "sqrt", "log")}, reps=2)
    err = {m: max(abs(r[m][0] - r["truth"][0]) for r in res.values()) for m in ("flat", "linear", "sqrt", "log")}
    assert err[name] < 1e-8 and all(v > 0.1 for m, v in err.items() if m != name)


def test_synthetic_truth_matches_generator(users):
    """Sample growth agrees with the analytic mean when tails are light enough to check."""
    rng, got, want = np.random.default_rng(1), [], None
    for _ in range(30):
        v, want = sy.generate(users, rng, 0.5, "finite")
        got.append(np.diff(v.value, axis=1).mean(0).sum())
    assert abs(np.mean(got) - want.sum()) < 4 * np.std(got) / 30 ** .5


def test_reproducible(users):
    a, b = (va.run(users, MODELS, reps=5) for _ in range(2))
    assert all(np.array_equal(a[k][m], b[k][m]) for k in a for m in a[k])
