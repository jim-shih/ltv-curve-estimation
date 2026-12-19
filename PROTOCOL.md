# Research protocol

**Status: exploratory research approved 2026-12-19, with revisions.** The forecasting model is not selected or fitted. Work stops at the research review checkpoint.

**Disclosure.** This is not a blind pre-registration. Market C means, standard errors, outlier influence and cohort splits, and the A/B curves, were inspected before the thresholds below were set. The thresholds are judgement calls.

## 1. Observations (established in the data)

**Support.** Last horizon with at least 500 mature users:

| Segment | Users | Market C | Market A | Market B |
|---|---|---|---|---|
| aurora | 6,227 | D180 (615) | D240 | D210 |
| borealis | 5,599 | D150 (1,080); D180 has 496 | D270 | none |
| cobalt | 1,755 | D150 (643) | D60 | not supplied |
| dune | 913 | D210 (643); D240 has 477 | D360 | D360 |
| ember | 393 | none | D360 | D360 |
| fjord | 361 | none | not supplied | D360 (549) |
| grove | 71 | none | none (max 113) | not supplied |
| harbor | 19 | none | none (max 154) | D270 (514) |

- Only dune, ember and fjord have a supported A/B value at D360. For aurora, borealis, cobalt and harbor, every A/B D360 figure is a fitted line or below 500 FTDs.
- Cobalt's only reference stops at D60, before Market C's own D150. It adds nothing at later horizons.
- Fjord's reference rises from 67.96 at D330 to 147.19 at D360.

**Extremes.** 500 users does not guarantee a stable mean.

| Cell | Users | Mean | Without its most influential user |
|---|---|---|---|
| borealis D60 | 3,025 | -3.12 | 6.02 |
| borealis D120 | 1,950 | -3.72 | 10.63 |
| cobalt D120 | 874 | -5.98 | 4.77 |
| aurora D120 | 2,016 | 31.90 | 22.23 |
| dune D180 | 700 | 34.76 | 30.16 |

**Immature columns.** They hold carried-forward values, and from D90 some hold partial accrual.

**Production rule.** Maximum-so-far on supported points, ordinary least squares on horizon days, floor at zero, then maximum-so-far again. Applied to the supplied A/B curves, this reproduces all 25 extrapolated cells within 0.01. Whether the first smoothing step was maximum-so-far or isotonic regression cannot be recovered.

**A and B disagree on shape.** D180/D30 is 3.3 vs 7.4 for aurora, 2.1 vs 3.0 for dune, 3.1 vs 6.2 for ember and 2.8 vs 4.3 for iris. B is steeper in all four.

**Cohorts may differ.** At D7, median VTD for users observed 90+ days vs fewer is 4.57 vs 2.40 (aurora), 3.73 vs 2.34 (borealis) and 4.39 vs 2.40 (cobalt). Not yet formally tested.

## 2. Data-generating process (working assumption)

V_i(n) is a user's net cumulative value: many users with small, early-settling value, plus a few with very large gains or losses. Users arrive over time, so horizon *n* is seen only for cohorts at least *n* days old. Segment sets user mix; market sets level and possibly shape.

## 3. Hypotheses and falsification

| | Hypothesis | Mathematical implication | Model consequence | Falsified if |
|---|---|---|---|---|
| H1 | A few users dominate the mean | Dropping one user moves the mean materially | Influence gate and tail-adjusted alternative | Leave-one-out shifts stay under 25% |
| H2 | Net VTD rises on average | E[V(n₂) − V(n₁)] ≥ 0 | Needed before any monotonic constraint; its bias must be measured too | A paired increment interval lies below zero |
| H3 | Cohorts are exchangeable | Older and newer users share the same early-horizon distribution | Mature-user mean represents all users | Permutation test on trimmed mean or median at D7/D30 rejects |
| H4 | Growth is linear in days | Mean increment per day is constant | Production extrapolation | Backtest errors are one-sided, or it loses to a flat line |
| H5 | Segment shape transfers across markets | log(θ_C(n)/θ_R(n)) is constant in n | Scale reference to Market C | Ratio trends with n, or a mismatched segment's shape predicts as well |

H5 counts as *supported* only if the interval for the ratio's drift across the overlap lies within ±25%. Merely failing to detect drift leaves it undecided.

## 4. Candidate methods

| | Method | Role |
|---|---|---|
| M0 | Market C mature-user raw mean | Reference estimator where count-eligible |
| M0w | Winsorised or other tail-adjusted mean | Candidate estimator only; must show lower error for the raw mean |
| M0b | Sum of paired mean increments | Check on M0 for changing cohort mix |
| M1 | Production linear extrapolation | Incumbent |
| M2 | Last supported Market C value held flat | Baseline M1 must beat |
| M3 | Market C level × reference shape, for A and B separately | Challenger |
| M4 | Equal-weight average of M1 and M3 | Challenger; weights are not tuned |
| NA | Blank | When no method qualifies |

M3 uses an additive version (Market C level + reference increment) if the Market C level is near zero or negative.

## 5. Validation

1. **Pseudo-snapshots, Market C.** Move the snapshot back 30, 60, 90 and 120 days, recompute eligibility, predict, and score against today's supported means. Covers aurora, borealis, cobalt and dune.
2. **Truncated A/B curves.** Hide horizons after D150 and predict D180-D360 with M1 and M2. Only supported observed cells count as truth. Eight curves have supported values through D360; these are the only test of D360 extrapolation.
3. **Cross-market transfer.** Predict B's later curve from its early level and A's shape, then the reverse. Four shared segments qualify: aurora, dune, ember, iris. Placebo: repeat with mismatched segments.
4. **Uncertainty.** User-level bootstrap, 2,000 resamples, fixed seed, plus backtest error for extrapolated cells.

**Limits.** Pseudo-snapshots reuse the same users, so they amount to about four independent cases and reach D210 at most. A/B truth is already smoothed, which flatters M1. Bootstrap intervals are too narrow under heavy tails, so treat them as a lower bound on uncertainty.

**Metrics.** Median absolute error and signed error, in VTD units and relative to the truth's standard error. No percentage errors where truth is near zero.

## 6. Adoption rules

**Observed cells**
- *Count eligibility*: at least 500 mature users. This is the assignment's rule and is strict.
- *Statistical reliability*: judged separately. If dropping the most influential user moves the mean by more than 25% or flips its sign, the cell is **fragile**. A fragile cell stays count-eligible.
- The raw mean is the reference value for both.

**Unsupported cells**
- M1 is used only if it beats M2 in validations 1 and 2.
- M3 or M4 replaces M1 for a segment only if all hold:
  1. lower median absolute error than M1 in at least 3 of 4 pseudo-snapshot segments;
  2. matched shapes beat mismatched ones in validation 3;
  3. H5 is supported for that segment;
  4. the reference cell is observed with at least 500 FTDs.
- If A and B both qualify and differ, report both as a range. Do not average the disagreement away.
- Blank the cell if no method qualifies, or if its 80% interval is wider than twice the absolute estimate.

**Segments with no supported cell** (ember, fjord, grove, harbor)
- Market C means are shown as descriptive only.
- Ember and fjord may show reference curves as labelled scenarios, not Market C estimates.
- Harbor has 19 users, too few to check any reference. Grove has no supported evidence in any market. Both are expected to stay blank.

**Evidence grades**: A observed, stable · B observed, fragile · C extrapolated, passed validation · D reference scenario · NA blank.

## 7. Decisions

| | Decision | Status after review, 2026-12-19 |
|---|---|---|
| D1 | Headline value for fragile cells | Raw mean is the reference estimand. Winsorising is a candidate method, not a default |
| D2 | 500-FTD threshold | Strict for count eligibility; reliability is assessed separately |
| D3 | Monotonic constraint | Not enforced until its assumptions and bias are investigated |
| D4 | Blanks versus complete curves | Blanks allowed. Estimates, scenarios and unsupported extrapolations are labelled separately |

## 8. Work plan

1. Integrity and maturity checks, support map, observed curves.
2. Extremes and cohort tests (H1-H3).
3. Validations 1-3, then method selection under section 6.
4. Recommended table, intervals, charts.
5. Summary and AI prompt record.

## Amendment log

| Date | Change | Reason |
|---|---|---|
| 2026-12-19 | Initial draft | None |
| 2026-12-19 | D1: winsorised headline withdrawn; raw mean is the reference | Reviewer: the objective is expected net value |
| 2026-12-19 | D2: count eligibility and statistical reliability separated | Reviewer |
| 2026-12-19 | D3: monotonic constraint suspended | Reviewer: assumptions and bias not yet investigated |
| 2026-12-19 | D4: blanks confirmed | Reviewer |
| 2026-12-19 | Exploratory phase added, with three workstreams and a review checkpoint | Reviewer |
