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
    n = 0
    for line in (ROOT / "docs/SUMMARY.md").read_text().splitlines():
        m = re.match(r"\| (aurora|borealis|cobalt|dune) \| (.*?) \| (.*?) \|", line)
        if not m:
            continue
        for h, v in re.findall(r"D(\d+) (-?\d+\.\d)", m[2]):
            r = cell[(m[1], int(h))]
            assert r["status"] == rc.STATUS[0] and float(v) == pytest.approx(r["recommended"], abs=.051)
            n += 1
        for h, v, lo, hi in re.findall(r"D(\d+) (\d+\.\d) \((\d+) to (\d+)\)", m[3]):
            r = cell[(m[1], int(h))]
            assert r["status"] == rc.STATUS[3] and float(v) == pytest.approx(r["recommended"], abs=.051)
            assert int(lo) == round(r["range_low"]) and int(hi) == round(r["range_high"])
            n += 1
    assert n == 18


def test_final_notebook_ran_cleanly_in_order():
    code = [c for c in json.loads((ROOT / "notebooks/market_c_ltv.ipynb").read_text())["cells"] if c["cell_type"] == "code"]
    assert [c["execution_count"] for c in code] == list(range(1, len(code) + 1))
    assert not any(o["output_type"] == "error" or o.get("name") == "stderr" for c in code for o in c["outputs"])


def test_summary_is_concise_and_prompt_record_is_complete():
    assert len((ROOT / "docs/SUMMARY.md").read_text().split()) <= 900
    assert len(re.findall(r"^## \d", (ROOT / "docs/AI_PROMPTS.md").read_text(), re.M)) >= 5
