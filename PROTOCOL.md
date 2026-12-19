# Research protocol

**Status: final, 2026-12-19.** No growth model was adopted. Section 11 sets recommendations; section 10 still governs validation. Where sections differ, the later one applies.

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

**Value lag.** Recorded values stop about 13 days before the snapshot that `days_observed` counts to. No user's value changes within 13 days of a horizon (0 of 13,150 user-intervals). This explains both the carried-forward and the partial values in immature columns. *Settled* users have `days_observed >= n + 13`. Counting only them, aurora D180 falls from 615 to 106 and cobalt D150 from 643 to 491.

**Production rule.** Maximum-so-far on supported points, ordinary least squares on horizon days, floor at zero, then maximum-so-far again. Applied to the supplied A/B curves, this reproduces all 25 extrapolated cells within 0.01. Whether the first smoothing step was maximum-so-far or isotonic regression cannot be recovered.

**A and B disagree on shape.** D180/D30 is 3.3 vs 7.4 for aurora, 2.1 vs 3.0 for dune, 3.1 vs 6.2 for ember and 2.8 vs 4.3 for iris. B is steeper in all four.

**Cohorts differ.** Among settled users at the same age, older vs newer users active between D30 and D60: aurora 23.6% vs 15.8%, borealis 20.7% vs 13.4%, dune 10.6% vs 22.9%. Cobalt shows no difference. The D7 medians first quoted here were distorted by the value lag.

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

**Status after exploration**

| | Status | Key evidence |
|---|---|---|
| H1 | Established | 16 of 43 eligible cells are fragile; 3 or fewer users can move 41 of them by 25% |
| H2 | Not falsified; weak test | Every increment starting at D90 or later has an interval including zero |
| H3 | Rejected for activity and typical value in some segments; undecided for the raw mean | Tails swamp any test of the raw mean |
| H4 | Contradicted in dune; undecided elsewhere | Dune's daily growth falls by 0.11 (0.03 to 0.21), and still falls without its top user |
| H5 | Not testable in Market C | Needs log-drift precision near 0.075; the best segment has 0.29 |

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

## 9. Changes proposed after exploration (approved with the conditions in section 10)

**Candidate model families**, in the order they would be considered

| | Family | Role | Would be rejected if |
|---|---|---|---|
| 1 | Raw mean of settled users | Reference inside the supported range | The data owner refutes the lag |
| 2 | Sum of paired increments | Check for changing cohorts | Later increments also differ by cohort |
| 3 | Slowing growth: active share × value per active user | Extrapolation scenario | Daily growth proves constant, or backtest errors are one-sided |
| 4 | Straight line (production) | Incumbent scenario | Backtest shows systematic overshoot |
| 5 | Held flat | Lower-growth scenario | Backtest shows systematic undershoot |
| 6 | Market A and B curves | Labelled scenarios only | Not testable in Market C |
| 7 | Winsorised mean | Sensitivity only | Already fails when gains dominate |

Dropped: weighting for maturity (identical to the mature mean), chain-ladder ratios (fail near zero or below) and purchase-based lifetime value models (need transactions or non-negative values).

**Falsification tests for the next phase**

| | Test | Decides |
|---|---|---|
| T1 | Ask the data owner for the two extract dates | Whether the 13-day correction stands |
| T2 | Pseudo-snapshots with the 13-day lag applied | Which families have large one-sided errors |
| T3 | Truncated A/B curves: straight line vs slowing vs flat | Growth shape to D360, with smoothing caveats |
| T4 | Paired later increments, older vs newer cohorts | Whether family 2 is also biased |
| T5 | Equal daily growth over longer windows (dune to D210) | H4 |
| T6 | Rerun the whole method without each top user | Whether a recommendation rests on one person |

**Rule changes**

| Current rule | Proposed | Reason |
|---|---|---|
| Values from all count-eligible users | Keep the official count, but take values from settled users and require 500 of them | Some eligible values are incomplete. The assignment says *only when* `days_observed >= n`, so a stricter subset complies |
| Fragile: one user moves the mean over 25% | Fragile: one user holds over 25% of variance, or the sign flips | Current gate depends on how near zero the mean is. Flags 32 of 43 cells instead of 16. Cutoff chosen after seeing the data |
| M3/M4 adoption route | Close it; A and B are scenarios only | H5 can't be tested |
| Better in 3 of 4 segments | Reject methods with large one-sided errors; otherwise keep the simplest | An equally good challenger passes 31% of the time |
| Median absolute error | Squared error, reported per segment with truth noise | Absolute error can misrank methods when truth is noisy and skewed |
| Blank if interval wider than twice the estimate | Maximum width in currency units, set by the business | Current rule blanks precise values near zero |
| Monotonic constraint (suspended) | Do not enforce | Adds 6 to 21 VTD at the last horizon if the truth is flat |

## 10. Model research rules (frozen before any candidate was run on Market C)

**Reviewer's conditions**
- Official counts follow the assignment: `days_observed >= n`. Estimation uses settled users; other maturity rules are tested as sensitivity.
- The raw mean stays the reference. No user is removed from any estimate.
- The fragility rule is a diagnostic only. Its cutoff was chosen after seeing the data.
- A/B curves are scenarios unless validation supports more. Monotonicity is not enforced.
- **Unresolved external requirements:** the two extract dates, and the uncertainty the business can accept. Neither is assumed.

**What counts as untouched data.** None of Market C is. Means, increments and cohort splits were seen during exploration. What had not been seen is how any candidate performs. Candidates therefore have no tuned settings, are listed in advance, and are each scored once.

**Target.** For base horizon *b* (last with 500 settled users at the simulated cutoff) and later horizon *h*, the raw mean of V(h) − V(b) over users settled at *h* today. Every model is scored on this same quantity.

**Candidates.** Daily growth c·t^−β, with c matched to the paired growth seen from D7 to the base.

| Model | β | Why |
|---|---|---|
| flat | no growth | Baseline |
| production | running maximum and straight line | Baseline |
| linear, sqrt, log | 0, 0.5, 1 | Fixed shapes |
| activity | decay rate of the share of users whose value changes | Tests whether activity alone explains slowing |
| activity_winsor | same | Sensitivity only; changes the estimand |

**Adoption.** The exact rules are in `RULES` in `research/validation.py`; a test checks their fingerprint. A candidate must have lower loss than both baselines, beat flat with a bootstrap interval, survive removing any segment or any of 40 influential users, and show no signed bias.

**Rule calibration on synthetic data, before freezing.** The first draft almost never adopted the true model, so two criteria were loosened: the interval test now applies against flat only, and the bias test is corrected for four segments. With every rule applied, the final rules adopt the activity model in 10-80% of runs where growth exists, and adopt nothing when there is none. (First published as 13-87%, which left out the user-removal rule.) They can't reliably tell neighbouring shapes apart.

**Classes**

| Class | Requires |
|---|---|
| Observed estimate | 500 users by the official count and 500 settled |
| Validated extrapolation | Adopted model, tested lead, and at least 70% synthetic coverage of 80% intervals under every tail |
| Conditional scenario | A supported base with a lead no longer than tested in that segment (aurora 100 days, borealis 110, cobalt 70, dune 120) or a supported A/B cell at that horizon; or no base, a supported A/B cell and at least 100 settled users at D30 |
| Unsupported | Everything else |

## 11. Recommendation rules (post hoc, 2026-12-19)

These were written after seeing the results. They decide what is reported and how, and do not change any validation result. **A recommended value is a historical reference value that passes these rules.** It is not a statement of precision or a forecast for future users.

| Status | Rule | Recommended value |
|---|---|---|
| Observed | 500 users with `days_observed >= n`, and the mean keeps its sign without its most influential user | Official mean |
| Observed, one user sets the sign | 500 users, but the sign flips without one | None; official mean reported |
| Observed, low support | 100-499 users, at least 95% of the segment mature, sign stable. Describes existing users only | None; official mean reported |
| Scenario range | Some evidence, but the level or growth can't be settled | None; named cases and a range |
| Unavailable | None of the above | None; reason stated |

- **Nothing beyond the data gets a recommended value**, because no growth model was adopted. This agrees with section 10 and with criterion 6 in `OBJECTIVE.md`.
- **One range rule for every scenario.** `case_low` and `case_high` span the named cases. `range_low` and `range_high` add the cell's own interval and the starting interval. Neither has a probability.
- **The slowing case uses chained steps**, the same rate the backtest scored.
- **Market A or B** enters only as a named case, from observed cells with 500 FTDs. Cases for aurora and dune stop at the longest tested lead unless a supported reference goes further.
- The 13-day settled rule is a sensitivity. It stays inside the backtests, which were frozen with it.

## Amendment log

| Date | Change | Reason |
|---|---|---|
| 2026-12-19 | Initial draft | None |
| 2026-12-19 | D1: winsorised headline withdrawn; raw mean is the reference | Reviewer: the objective is expected net value |
| 2026-12-19 | D2: count eligibility and statistical reliability separated | Reviewer |
| 2026-12-19 | D3: monotonic constraint suspended | Reviewer: assumptions and bias not yet investigated |
| 2026-12-19 | D4: blanks confirmed | Reviewer |
| 2026-12-19 | Exploratory phase added, with three workstreams and a review checkpoint | Reviewer |
| 2026-12-19 | Section 1: "carried forward, partial from D90" replaced by the 13-day value lag | Found by two agents separately; confirmed from the raw file |
| 2026-12-19 | Section 1: D7 cohort medians replaced by settled-user activity | The medians were distorted by the lag; cobalt's difference disappears |
| 2026-12-19 | Section 3: hypothesis statuses added | Exploration results |
| 2026-12-19 | Section 9 added: proposals only, sections 4-6 unchanged | Needs reviewer approval |
| 2026-12-19 | Section 9 approved with conditions; section 10 added and frozen | Reviewer; calibrated on synthetic data only |
| 2026-12-19 | Section 10: adoption rate corrected from 13-87% to 10-80% | Independent validator: the first figure skipped one rule |
| 2026-12-19 | Section 10: scenario leads capped per segment, after results were seen | Validator and red-team. Stricter than the frozen rule; moves three cells to unsupported |
| 2026-12-19 | "Falsified" replaced by "rejected by the bias test" for interval-based results | Red-team: the test rejects correct models too often |
| 2026-12-19 | Section 11 added. Official means replace settled means as the headline; aurora D180 and cobalt D150 become observed | Reviewer; audit and X3. The settled rule was excluding an extreme user without saying so |
| 2026-12-19 | Statistical validation separated from practical use | Reviewer |
| 2026-12-19 | One user setting the sign replaces the 25% variance share as the planning rule | The share flags 32 of 43 official cells and separates nothing. Chosen after seeing the data |
| 2026-12-19 | Section 11: dune D360 loses its single value | Reviewer: 150 days past support, longest tested lead 120 |
| 2026-12-19 | Section 11: ember D7-D60 becomes low-support history, with no recommended value | Reviewer: covering today's users says nothing about future ones |
| 2026-12-19 | Section 11: scenario ranges now include sampling error | Independent validator: 13 of 14 checkable ranges were narrower than the cell's own 90% interval |
| 2026-12-19 | Behavioural features: none adopted, no extra experiment run | They predict activity and size of movement, not the mean |
| 2026-12-19 | Section 11: the status "Planning estimate" is withdrawn. Its six values become scenarios | Final review: no past test starts as late as these, aurora's growth is not identified, and dune's level is contradicted by users already past D240 |
| 2026-12-19 | The slowing case uses chained steps, not one fixed group | Final review: the rate shown was not the rate tested. Values move by 0.5 or less |
| 2026-12-19 | Tolerance counts distance to the farthest end of the interval, for observed values only | Final review: half-width understates it, and sensitivity ranges were mixed in |
| 2026-12-19 | Section 11: meaning of "recommended" spelled out. No rule or value changed | Editorial review |
