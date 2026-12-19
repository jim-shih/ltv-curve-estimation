"""Operating characteristics of the frozen rules on synthetic markets: false adoption, power, interval coverage."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import polars as pl

import synthetic as sy
import validation as va
from common import ROOT, SEED
from models import MODELS

SCENARIOS = [(b, t, z) for t in sy.TAILS for b, z in ((0.0, False), (0.6, False), (1.2, False), (0.6, True))]


def one(task):
    i, (beta, tail, zero), reps, boots, check_users = task
    u0 = va.load_users()
    rng = np.random.default_rng([SEED, i])
    hits, cover, width = {m: 0 for m in va.RULES["eligible_candidates"]}, {m: [] for m in MODELS}, []
    bias = {m: [] for m in MODELS}
    for r in range(reps):
        u, inc = sy.generate(u0, rng, beta, tail, zero)
        res = va.run(u, MODELS, reps=boots, seed=r)
        for row in va.decide(u, MODELS, res, check_users=check_users).to_dicts():
            hits[row["model"]] += row["adopted"]
        cum = np.r_[0, np.cumsum(inc)]
        for (s, back, b, h), d in res.items():
            true = cum[va.HORIZONS.index(h)] - cum[va.HORIZONS.index(b)]
            for m in MODELS:
                lo, hi = np.quantile(d[m][1:], [.1, .9])
                cover[m].append(lo <= true <= hi)
                bias[m].append(d[m][0] - true)
    return [(beta, tail, zero, m, hits.get(m, 0) / reps, float(np.mean(cover[m])), float(np.median(bias[m])), reps) for m in MODELS]


def table(reps=40, boots=200, check_users=0):
    with ProcessPoolExecutor(4) as ex:
        rows = [x for part in ex.map(one, [(i, s, reps, boots, bool(check_users)) for i, s in enumerate(SCENARIOS)]) for x in part]
    return pl.DataFrame(rows, orient="row", schema=["beta", "tail", "zero_growth", "model", "adopted_share", "coverage80", "median_bias", "reps"])


if __name__ == "__main__":
    t = table(*(int(a) for a in sys.argv[1:]))
    t.write_csv(ROOT / f"results/harness_check{'_users' if len(sys.argv) > 3 else ''}.csv")
    with pl.Config(tbl_rows=200, tbl_formatting="ASCII_MARKDOWN", tbl_hide_column_data_types=True, tbl_hide_dataframe_shape=True):
        print(t.pivot(on="model", index=["tail", "beta", "zero_growth"], values="adopted_share"))
        print(t.pivot(on="model", index=["tail", "beta", "zero_growth"], values="coverage80"))
