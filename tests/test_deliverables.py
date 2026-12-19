"""The notebook, the written summary and the CSV must tell the same story."""
import json
import re

import polars as pl
import pytest

import recommend as rc
from common import ROOT


@pytest.fixture(scope="module")
def csv():
    return pl.read_csv(ROOT / "results/recommendation.csv", infer_schema_length=None)


def test_summary_values_match_the_table(csv):
    cell = {(r["segment"], r["horizon"]): r for r in csv.to_dicts()}
    text = (ROOT / "docs/SUMMARY.md").read_text()
    n = 0
    for line in text.splitlines():
        m = re.match(r"\| (aurora|borealis|cobalt|dune) \| (D7 .*?) \|", line)
        for h, v in re.findall(r"D(\d+) (-?\d+\.\d)", m[2]) if m else []:
            r = cell[(m[1], int(h))]
            assert r["status"] == rc.STATUS[0] and float(v) == pytest.approx(r["recommended"], abs=.051)
            n += 1
    assert n == 14
    a, d = cell[("aurora", 210)], cell[("dune", 240)]
    assert [round(a[k]) for k in ("if_flat", "if_slowing", "if_grows_like_A", "if_grows_like_B")] == [31, 32, 36, 57]
    assert [round(d[k]) for k in ("if_flat", "if_slowing", "if_grows_like_A", "if_grows_like_B")] == [43, 43, 44, 49] or round(d["if_slowing"]) == 44
    for s, h, days in (("borealis", 180, 4), ("dune", 240, 5), ("cobalt", 180, 19), ("aurora", 210, 27)):
        assert cell[(s, h)]["days_until_500"] == days and f"| {s} D{h} | {days} |" in text


def test_summary_does_not_repeat_corrected_claims():
    text = (ROOT / "docs/SUMMARY.md").read_text().lower()
    for phrase in ("following the same users", "planning estimate", "straight line overshot", "likely near", "can't reduce it", "worth less"):
        assert phrase not in text


def test_dune_arrival_shares_match_the_data():
    u = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
    share = lambda c: 100 * (u.filter(c)["segment"] == "segment_dune").mean()
    assert share(pl.col("days_observed") >= 120) == pytest.approx(14.1, abs=.05)
    assert share(pl.col("days_observed") < 60) == pytest.approx(.6, abs=.05)
    assert "14% of users observed 120+ days, but 0.6% of the last 60 days' arrivals" in (ROOT / "docs/SUMMARY.md").read_text()


def test_share_of_users_changing_falls_by_about_a_third_everywhere():
    u = pl.read_parquet(ROOT / "data/market_c_user_level.parquet").filter(pl.col("days_observed") >= 163)
    for s in ("aurora", "borealis", "cobalt", "dune"):
        d = u.filter(pl.col("segment") == f"segment_{s}")
        rate = lambda a, b: ((d[f"vtd_d{b}"] - d[f"vtd_d{a}"]).abs() > 1e-9).mean()
        assert .58 < rate(120, 150) / rate(30, 60) < .70


@pytest.mark.parametrize("name", ["market_c_ltv", "data_generating_process"])
def test_notebooks_ran_cleanly_in_order(name):
    path = ROOT / f"notebooks/{name}.ipynb"
    assert path.is_file(), f"Missing required notebook: {name}"
    code = [c for c in json.loads(path.read_text())["cells"] if c["cell_type"] == "code"]
    assert [c["execution_count"] for c in code] == list(range(1, len(code) + 1))
    assert not any(o["output_type"] == "error" or o.get("name") == "stderr" for c in code for o in c["outputs"])


def test_summary_is_concise_and_prompt_record_is_complete():
    assert len((ROOT / "docs/SUMMARY.md").read_text().split()) <= 900
    assert len(re.findall(r"^## \d", (ROOT / "docs/AI_PROMPTS.md").read_text(), re.M)) >= 8
