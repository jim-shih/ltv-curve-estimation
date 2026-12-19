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
    for phrase in ("following the same users", "planning estimate", "straight line overshot"):
        assert phrase not in text


def test_final_notebook_ran_cleanly_in_order():
    code = [c for c in json.loads((ROOT / "notebooks/market_c_ltv.ipynb").read_text())["cells"] if c["cell_type"] == "code"]
    assert [c["execution_count"] for c in code] == list(range(1, len(code) + 1))
    assert not any(o["output_type"] == "error" or o.get("name") == "stderr" for c in code for o in c["outputs"])


def test_summary_is_concise_and_prompt_record_is_complete():
    assert len((ROOT / "docs/SUMMARY.md").read_text().split()) <= 900
    assert len(re.findall(r"^## \d", (ROOT / "docs/AI_PROMPTS.md").read_text(), re.M)) >= 6
