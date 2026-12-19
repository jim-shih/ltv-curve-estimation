"""Hand-computed checks of the decision layer."""
import numpy as np
import pytest

import validation as va

NAMES = ["flat", "production", "linear", "sqrt", "log", "activity"]


def toy(errors, truth=(10., 8., 12., 9., 11.), segs=("aurora", "dune")):
    """One cell per segment. errors: model -> (point, replicate...) errors around truth."""
    t = np.array(truth)
    return {(s, 30, 90, 120): {"truth": t, **{m: t + np.array(errors[m], float) for m in errors}} for s in segs}


def test_loss_is_scaled_by_truth_se():
    r = toy({"log": (3, 0, 0, 0, 0)})
    se = np.std([8, 12, 9, 11])
    assert va.losses(r, "log")["aurora"][0] == pytest.approx(9 / se ** 2)


def test_compare_sign_pairing_and_basic_interval():
    r = toy({"log": (1, 1, 2, 0, 1), "flat": (3, 3, 3, 3, 4)})
    se2 = np.var([8, 12, 9, 11])
    d = (np.array([1, 1, 4, 0, 1]) - np.array([9, 9, 9, 9, 16])) / se2
    c = va.compare(r, "log", "flat")
    a = (1 - va.RULES["comparison_interval"]) / 2
    lo, hi = np.quantile(d[1:], [a, 1 - a])
    assert c["diff"] == pytest.approx(d[0]) and c["diff"] < 0
    assert (c["lo"], c["hi"]) == (pytest.approx(2 * d[0] - hi), pytest.approx(2 * d[0] - lo))


def test_signed_error_uses_four_segment_correction():
    e = np.r_[1.0, np.linspace(0, 1, 1001)]
    r = {("aurora", 30, 90, 120): {"truth": np.zeros(1002), "log": e}}
    m, lo, hi = va.signed_error(r, "log")["aurora"]
    assert (m, lo, hi) == (1.0, pytest.approx(.05 / 8), pytest.approx(1 - .05 / 8))


def decide_with(monkeypatch, errors, drop_errors=None):
    r = toy(errors)
    u = va.Users(np.array(["aurora", "aurora", "dune"]), np.zeros(3), np.zeros((3, 17)))
    monkeypatch.setattr(va, "influential", lambda u: [0, 1])
    calls = iter(drop_errors or [errors, errors])
    monkeypatch.setattr(va, "run", lambda *a, **k: {key: {m: v[:1] for m, v in x.items()} for key, x in toy(next(calls)).items()})
    return {d["model"]: d for d in va.decide(u, dict.fromkeys(NAMES), r).to_dicts()}


GOOD = {"flat": (6, 6, 6, 6, 6), "production": (9, 9, 9, 9, 9), "linear": (7, 7, 7, 7, 7), "sqrt": (1, -1, 1, -1, 1), "log": (7, 7, 7, 7, 7), "activity": (7, 7, 7, 7, 7)}


def test_decide_accepts_a_clear_winner_only(monkeypatch):
    d = decide_with(monkeypatch, GOOD)
    assert d["sqrt"]["adopted"] and not any(d[m]["adopted"] for m in ("linear", "log", "activity"))


def test_decide_requires_every_user_removal(monkeypatch):
    bad = GOOD | {"sqrt": (8, 8, 8, 8, 8)}
    d = decide_with(monkeypatch, GOOD, [GOOD, bad])
    assert not d["sqrt"]["survives_user_removal"] and not d["sqrt"]["adopted"]


def test_decide_requires_the_interval_against_flat(monkeypatch):
    noisy = GOOD | {"sqrt": (5, 0, 0, 5, -5)}
    d = decide_with(monkeypatch, noisy)
    assert d["sqrt"]["lower_loss"] and not d["sqrt"]["beats_flat_interval"] and not d["sqrt"]["adopted"]


def test_ten_influential_users_per_segment():
    u = va.load_users()
    i = va.influential(u)
    assert len(set(i)) == 40 and all((u.segment[i] == s).sum() == 10 for s in va.MAIN)


def test_lookahead_inside_run():
    """Corrupting values after the cutoff may change the truth but no forecast."""
    from models import MODELS
    u = va.load_users()
    k = va.RULES["cutoffs_days_back"]
    va_res = va.run(u, MODELS, reps=3)
    bad = u.value.copy()
    bad[(u.observed - min(k) - 13)[:, None] < va.H] += 1e6
    res = va.run(va.Users(u.segment, u.observed, bad), MODELS, reps=3)
    assert all(np.array_equal(res[c][m], va_res[c][m]) for c in res for m in MODELS)
    assert any(not np.array_equal(res[c]["truth"], va_res[c]["truth"]) for c in res)
