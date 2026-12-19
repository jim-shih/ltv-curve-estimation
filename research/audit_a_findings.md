# Audit A: data correctness and assignment compliance

Official numbers were computed from the brief, dictionary and parquet files before any project code or result was opened. Code: `uv run python research/audit_a.py`. Tables: `results/audit_official.csv`, `results/audit_production.csv`.

*Official* = `days_observed >= n`. *Settled* = `days_observed >= n + 13`, a project rule that is not in the brief. Notebook references are zero-based cell numbers.

## 1. Agreement

- All 136 cells appear once. `official_n` matches in 136 of 136; `official_mean` matches to the file's 4-decimal rounding.
- 43 cells reach 500 FTDs: aurora to D180, borealis to D150, cobalt to D150, dune to D210. None in ember, fjord, grove or harbor.
- All 25 extrapolated A/B cells reproduce within 0.0074, using only observed cells with at least 500 FTDs.

## 2. Production-style baseline (official values)

| Segment | Supported to | Slope per day | Last supported, raw → smoothed | D360, maximum-so-far | D360, isotonic |
|---|---|---|---|---|---|
| aurora | D180 | 0.2019 | 30.71 → 31.90 | 74.41 | 70.93 |
| borealis | D150 | 0.0103 | -3.73 → 4.47 | 7.11 | 1.73 |
| cobalt | D150 | 0.0489 | -37.85 → 14.08 | 26.43 | 8.43 |
| dune | D210 | 0.1139 | 42.55 → 42.55 | 58.10 | 58.17 |

Ambiguities in the five steps:
- **Step 2, maximum-so-far or isotonic.** A/B cannot settle it, because the supplied points are already monotone. It matters for borealis and cobalt, little for aurora and not for dune. Isotonic here is weighted by FTD count.
- **Step 5.** The reference settles this one: A borealis D270 stays 45.34 and D300 is lifted to 45.34, which is maximum-so-far.
- **Observed values under 500.** In fitted reference curves they are replaced by the line (A cobalt D90, 379 FTDs). In unfitted ones they stay labelled `observed` (A grove, A harbor, B borealis).
- The zero floor never binds in Market C. Smoothing, not the floor, hides the negative means in borealis and cobalt.

## 3. Compliance

| Brief item | Status | Evidence |
|---|---|---|
| 1 Observed VTD and FTD count | Met in the CSV; partly in notebooks | `reliability_map.csv`. No notebook lists the official values for ember, fjord, grove or harbor (modeling cell 25 points to the CSV) |
| 2 Support assessment | Met, with an added rule | Official counts are right; classes also require 500 settled users |
| 3 A/B evidence | Met | Only observed cells with at least 500 FTDs are used |
| 4 Decide each value | Partly | 48 scenario cells list alternatives with no chosen value or blank |
| 5 Extremes | Partly | Influence in the map is settled-only; the two cells that change class have none |
| 6 Uncertainty and limits | Met, with the overstatements below | note.md, modeling cells 26-29. Scenario cells have no interval |
| Deliverable 1, notebook | Partly | Two research notebooks exist. `notebooks/market_c_ltv.ipynb`, which `just run` executes, does not |
| Deliverable 2, summary | Not met | `docs/SUMMARY.md` does not exist |
| Deliverable 3, AI prompts | Met to date | `docs/AI_PROMPTS.md`; the current review phase is not logged yet |
| Maturity and sample size | Partly | Correct counts, but the headline uses another rule |
| Judgement under limited data | Met | No unvalidated forecast is called validated |
| Use of mature markets | Met | No reference hygiene errors |
| Clarity and practical usefulness | Partly | No single recommended curve yet |

The project says itself that the final notebook and summary are not started (note.md:155).

## 4. Confirmed discrepancies

**D1. Settled means are the headline and are labelled "observed".** classify.py:45-52 fills `estimate` from settled users and calls the cell "Observed estimate". note.md:127 recommends it. Modeling cells 22-23 plot it as "Observed raw mean" without saying it is settled. `official_mean` is a side column with no interval or influence figure. Largest differences:

| Cell | Official (n) | Settled (n) |
|---|---|---|
| borealis D150 | -3.73 (1,080) | -28.75 (542) |
| aurora D150 | 27.44 (1,444) | 18.30 (1,170) |
| aurora D120 | 31.90 (2,016) | 38.43 (1,635) |

**D2. Two cells lose official support.** Aurora D180 (615 official, 106 settled) and cobalt D150 (643, 491) become "Conditional scenario". No other cell changes. Their reason text does mention the official count.

**D3. Aurora scenarios sit below an officially supported observation.** They start from settled D150 = 18.30, giving 18.30 to 23.39 at D180. The official D180 mean is 30.71, or 25.94 without one user. The settled D180 mean is also higher, 33.14 on 106 users.

**D4. The settled rule drops extreme users from specific cells.** Nobody is removed explicitly, but:
- cobalt D150 loses user_06403 (-29,014, observed 160 days). Official -37.85; without that one user 7.29; settled 6.56.
- aurora D150 loses user_04719 (+11,475, observed 155 days). Official 27.44; without that one user 19.51; settled 18.30.

So most of the aurora D150 and cobalt D150 differences are about who is included, not missing days. Rough size of the missing days, as unsettled share × 13 days × the same-user D120-150 daily gain: 0.2 for aurora D150, 0.7 for aurora D180, 0.3 for cobalt D150. Exploration cell 5 says this for cobalt; nothing says it for aurora D150.

**D5. "Last observed horizon" is wrong under the brief.** note.md:134-141 and modeling cell 26 use aurora D150 and cobalt D120. Officially they are D180 and D150.

**D6. The production baseline is missing from the 136-cell table.** `scenario_linear` is a different method: no running maximum, and anchored on paired growth. note.md:128 calls it "straight-line growth". At aurora D240 it gives 32.48; production on official values gives 50.19.

**D7. Log errors are reported as percentages.** experiments.md:32 gives "about 15%, log 35%, flat 51%". Those are median absolute log errors. The median percentage errors are 16%, 29% and 40%. The ranking is unchanged.

**D8. "Far more than any modelled growth" is false.** experiments.md:35. In `e5_tails.csv`, production growth for aurora is 41.2 against a one-loss shift of 24.8. It holds for the non-production shapes.

**D9. Average error overstates the gain from flat.** note.md:132 says error "falls from 22.0 to -0.5". The -0.5 comes from offsetting errors: aurora -6.2, dune -5.1, borealis +2.2, cobalt +11.8. The RMSE comparison (28.2 to 11.2) is sound.

**D10. "It is the estimand itself" is too strong.** note.md:127. OBJECTIVE.md:17 says the data identify older cohorts only, and H3 is rejected for activity in some segments.

**D11. Two of the 14 main-segment scenario cells lack the stated growth scenarios.** note.md:128. Borealis D270 and dune D360 have only an A/B-scaled value.

**D12. Some blank reasons are incomplete.** Harbor's says "only 17 settled users at D30"; it omits the official 18 and that Market B is supported to D270. Cobalt D210 and D240 do not mention their 167 and 58 official users.

## 5. Protocol rules that are not in the brief

| Rule | Where | Effect |
|---|---|---|
| 13-day settled rule | PROTOCOL.md:168, 179, 207 | D1-D5 |
| No monotonic constraint | PROTOCOL.md:174, 182 | Allowed, since the brief describes production rather than requiring it; needs stating beside the baseline |
| Lead caps of 70-120 days | PROTOCOL.md:209 | Blanks cobalt D210-D360; with no A/B support, also aurora D270+ and borealis D300+ |
| At least 100 settled users at D30 | PROTOCOL.md:209 | Blanks harbor despite B's supported curve |
| Fragility cutoff of 25% of variance | PROTOCOL.md:169, 181 | Diagnostic only |

The lag pattern itself is real: 0 changes in 13,150 user-intervals, and every user observed 0-12 days has zero at all horizons. The cause is unconfirmed.

## 6. Extremes, negatives and references

- No user is explicitly removed from an estimate; see D4 for the indirect effect. Winsorised results are sensitivity only.
- Negative values are preserved, for example borealis D60 at -3.93 settled and -3.12 official.
- `ref_A` and `ref_B` contain only observed values with at least 500 FTDs, in all 136 rows. No extrapolated A/B value is used as evidence.

## 7. Numbers checked

Matched, from raw data or the result CSVs:
- **Counts:** all eight user totals; last supported horizons; 43 eligible cells; 16 fragile under the official gate; 30 of 41 under the settled gate; class totals 41, 48, 47.
- **PROTOCOL.md:28-40:** all five extreme-value rows; 13,150 intervals; 106 and 491; all four D180/D30 pairs.
- **Behaviour:** activity 22% to 14%; 57% never change after D7; top 1% hold 68%; 67% vs 4% persistence; cohort activity in four segments, **including dune, which the lead had not rechecked**; dune slowdown 0.11, and 0.07 without one user.
- **Users:** user_04812 lost 27,698 in one interval; user_07420 gained 3,760.
- **Backtest CSVs:** E1 losses and average errors, E3 intervals, E4 losses, E6 factors, E7 decisions, E8 range, the uncertainty and tolerance tables, adoption range 10-80%.

The E8 upper figure (76%) belongs to the sensitivity-only winsorised model; every other model covers 43-65%.

## 8. Suspicions and limits

- redteam_findings.md section 4 counts the best D360 shape as sqrt 4, linear 2, log 1, production 1. From `e2_ab.csv` I get sqrt 3, linear 2, log 1, production 2 at D360 from base D150. The definition may differ; "no shape wins 6 of 8" holds either way.
- "Frozen and committed before any candidate was run" (experiments.md:23) was not checked: git was off limits.
- Not rerun: simulations (interval coverage, monotonic bias of 6-21, winsorising), bootstrap intervals, and the red-team's 26.5 of 37.7 split.
- The cause of the lag, and whether A/B share it, cannot be determined from the supplied data.
