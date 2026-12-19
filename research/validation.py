"""Validation harness: pseudo-snapshots, sufficient statistics, truth, paired user bootstrap, frozen rules.

Models never see raw values. They receive `Stats`, built only from cells settled at the simulated cutoff.
"""
import hashlib
import json
from dataclasses import dataclass

import numpy as np
import polars as pl

from common import HORIZONS, ROOT, SEED, THRESHOLD

H = np.array(HORIZONS)
MAIN = ["aurora", "borealis", "cobalt", "dune"]

# Frozen before any candidate was run on Market C. tests/test_acceptance.py checks the hash.
RULES = {
    "lag_days": 13,
    "cutoffs_days_back": [30, 60, 90, 120],
    "min_users": 500,
    "min_fit_points": 4,
    "primary_target": "growth from base horizon b to h, raw mean over users settled at h today",
    "primary_loss": "squared growth error / squared bootstrap SE of true growth, averaged over cells within segment, then over segments",
    "bootstrap_reps": 1000,
    "eligible_candidates": ["linear", "sqrt", "log", "activity"],
    "baselines": ["flat", "production"],
    "sensitivity_only": ["activity_winsor"],
    "comparison_interval": 0.975,
    "adopt_requires": [
        "lower primary loss than both baselines",
        "basic bootstrap interval for the loss difference against flat lies below zero",
        "lower loss than both baselines after removing any one segment",
        "lower loss than both baselines after removing any one of the 10 most influential users per segment",
        "mean signed error interval (95% across four segments, Bonferroni) includes zero in every segment",
    ],
    "if_several_pass": "use the lowest primary loss; report the others as model uncertainty",
    "validated_extrapolation_requires": [
        "adopted model", "lead no longer than tested in that segment",
        "synthetic 80% interval coverage of at least 70% under every tail, at the simulated beta nearest the estimated one"],
    "scenario_requires": "a count-eligible settled base and either a tested lead (120 days) or a supported A/B cell at that horizon; or, without a base, a supported A/B cell and at least 100 settled Market C users at D30",
    "otherwise": "unsupported",
}


def rules_hash() -> str:
    return hashlib.sha256(json.dumps(RULES, sort_keys=True).encode()).hexdigest()[:16]


@dataclass
class Users:
    segment: np.ndarray
    observed: np.ndarray  # days_observed
    value: np.ndarray  # users x horizons, as recorded

    def take(self, keep) -> "Users":
        return Users(self.segment[keep], self.observed[keep], self.value[keep])


def load_users() -> Users:
    df = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
    return Users(df["segment"].str.strip_prefix("segment_").to_numpy().astype(str), df["days_observed"].to_numpy(),
                 df.select([f"vtd_d{h}" for h in HORIZONS]).to_numpy())


def snapshot(u: Users, back: int, lag: int = RULES["lag_days"]) -> np.ndarray:
    """Values settled `back` days ago; everything later is NaN."""
    return np.where((u.observed - back - lag)[:, None] >= H, u.value, np.nan)


def official_counts(u: Users, segment: str, back: int = 0) -> np.ndarray:
    return ((u.observed[u.segment == segment] - back)[:, None] >= H).sum(0)


@dataclass
class Stats:
    """Weighted statistics for one segment at one cutoff. First axis: bootstrap replicate."""
    n: np.ndarray
    mean: np.ndarray
    inc: np.ndarray  # paired mean change into horizon j+1, same users
    inc_winsor: np.ndarray
    active: np.ndarray  # share of users whose value changed


def _ratio(a, b):
    return np.divide(a, b, out=np.full(np.broadcast(a, b).shape, np.nan), where=b > 0)


def make_stats(x: np.ndarray, w: np.ndarray | None = None) -> Stats:
    w = np.ones((1, len(x))) if w is None else w
    ok = ~np.isnan(x)
    dx = np.where(ok[:, 1:], np.diff(np.nan_to_num(x), axis=1), 0.0)
    clipped = dx.copy()
    for j in range(dx.shape[1]):
        if ok[:, j + 1].any():
            clipped[ok[:, j + 1], j] = np.clip(dx[ok[:, j + 1], j], *np.quantile(dx[ok[:, j + 1], j], [.005, .995]))
    n = w @ ok.astype(float)
    return Stats(n, _ratio(w @ np.nan_to_num(x), n), _ratio(w @ dx, n[:, 1:]), _ratio(w @ clipped, n[:, 1:]),
                 _ratio(w @ (dx != 0).astype(float), n[:, 1:]))


def base_index(n: np.ndarray) -> int:
    """Last horizon of the unbroken run with enough settled users; -1 if none."""
    bad = np.flatnonzero(n < RULES["min_users"])
    return (bad[0] if len(bad) else len(n)) - 1


def weights(n: int, reps: int, rng) -> np.ndarray:
    """Row 0 is the real sample; the rest are multinomial user resamples."""
    w = rng.multinomial(n, np.full(n, 1 / n), size=reps).astype(float)
    return np.vstack([np.ones(n), w])


def run(u: Users, models: dict, reps: int = RULES["bootstrap_reps"], lag: int = RULES["lag_days"], seed: int = SEED) -> dict:
    """Backtest every model. Returns {(segment, back, base, h): {"truth": array, model: array}}; index 0 = point estimate."""
    rng = np.random.default_rng(seed)
    segs = [s for s in MAIN if (u.segment == s).any()]
    w = {s: weights((u.segment == s).sum(), reps, rng) for s in segs}
    today = snapshot(u, 0, lag)
    out = {}
    for back in RULES["cutoffs_days_back"]:
        past = snapshot(u, back, lag)
        st = {s: make_stats(past[u.segment == s], w[s]) for s in segs}
        base = {s: base_index(st[s].n[0]) for s in segs}
        for s in segs:
            b = base[s]
            if b + 1 < RULES["min_fit_points"]:
                continue
            x = today[u.segment == s]
            targets = [j for j in range(b + 1, len(H)) if (~np.isnan(x[:, j])).sum() >= RULES["min_users"]]
            if not targets:
                continue
            growth = {m: f(st, base, s, np.array(targets)) for m, f in models.items()}
            for i, j in enumerate(targets):
                ok = ~np.isnan(x[:, j])
                d = np.where(ok, np.nan_to_num(x[:, j]) - np.nan_to_num(x[:, b]), 0.0)
                out[(s, back, int(H[b]), int(H[j]))] = {"truth": _ratio(w[s] @ d, w[s] @ ok.astype(float)),
                                                        **{m: g[:, i] for m, g in growth.items()}}
    return out


def losses(res: dict, model: str, scale: dict | None = None) -> dict:
    """Standardised squared error per segment, one value per replicate."""
    by = {}
    for key, r in res.items():
        se = r["truth"][1:].std() if scale is None else scale[key]
        by.setdefault(key[0], []).append(((r[model] - r["truth"]) / se) ** 2)
    return {s: np.mean(v, axis=0) for s, v in by.items()}


def compare(res: dict, model: str, baseline: str) -> dict:
    a, b = losses(res, model), losses(res, baseline)
    d = np.mean([a[s] - b[s] for s in a], axis=0)
    tail = (1 - RULES["comparison_interval"]) / 2
    lo, hi = np.quantile(d[1:], [tail, 1 - tail])
    per = {s: float(a[s][0] - b[s][0]) for s in a}
    jack = [np.mean([v for t, v in per.items() if t != s]) for s in per] if len(per) > 1 else [d[0]]
    return {"diff": float(d[0]), "lo": float(2 * d[0] - hi), "hi": float(2 * d[0] - lo), "worst_without_one_segment": float(max(jack)), "per_segment": per}


def signed_error(res: dict, model: str) -> dict:
    by = {}
    for (s, *_), r in res.items():
        by.setdefault(s, []).append(r[model] - r["truth"])
    out = {}
    for s, v in by.items():
        e = np.mean(v, axis=0)
        out[s] = (float(e[0]), *map(float, np.quantile(e[1:], [.05 / 8, 1 - .05 / 8])))
    return out


def influential(u: Users, k: int = 10) -> list[int]:
    """The k users per main segment with the largest recorded |value| at any horizon."""
    peak = np.abs(u.value).max(1)
    return [int(i) for s in MAIN for i in np.flatnonzero(u.segment == s)[np.argsort(-peak[u.segment == s])[:k]]]


def decide(u: Users, models: dict, res: dict, check_users: bool = True) -> pl.DataFrame:
    """Apply RULES["adopt_requires"] to each eligible candidate."""
    without = []
    if check_users:
        for i in influential(u):
            r = run(u.take(np.arange(len(u.observed)) != i), models, reps=0)
            # keep the full-sample scale so removing a user cannot change the units
            sc = {key: res[key]["truth"][1:].std() if key in res else np.nan for key in r}
            r = {key: v for key, v in r.items() if key in res}
            without.append({m: np.mean([v[0] for v in losses(r, m, sc).values()]) for m in models})
    rows = []
    for m in RULES["eligible_candidates"]:
        c = {b: compare(res, m, b) for b in RULES["baselines"]}
        bias = signed_error(res, m)
        checks = [all(x["diff"] < 0 for x in c.values()), c["flat"]["hi"] < 0,
                  all(x["worst_without_one_segment"] < 0 for x in c.values()),
                  all(w[m] < min(w[b] for b in RULES["baselines"]) for w in without) if without else None,
                  all(lo <= 0 <= hi for _, lo, hi in bias.values())]
        rows.append((m, *checks, all(x is not False for x in checks)))
    return pl.DataFrame(rows, orient="row", schema={"model": pl.String, "lower_loss": pl.Boolean, "beats_flat_interval": pl.Boolean,
                        "survives_segment_removal": pl.Boolean, "survives_user_removal": pl.Boolean, "no_signed_bias": pl.Boolean, "adopted": pl.Boolean})
