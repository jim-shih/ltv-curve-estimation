# Final review A: the six planning estimates

Retrospective diagnostic on data already seen. No new candidate, no rule change. Code: `research/final_review_a.py`; tables: `results/review_a_*.csv`. VTD throughout; errors are predicted minus actual.

**Recommendation: policy C.** Keep the 37 observed values and turn all six planning estimates into scenario ranges, with the slowing-growth figure shown as one named case. The six aren't shown to be wrong. The frozen rules allow them only as scenarios, no test starts as late as they do, and for aurora the growth choice is not settled by past error.

## 1. Decision consistency

| Group | Cells | Basis |
|---|---|---|
| Observed, allowed by the frozen rules | 36 | 500 users by both the official and the settled count |
| Observed, allowed by the assignment's rule only | 1 | Aurora D180: 615 official users, 106 settled. Frozen class: conditional scenario. Admitted by the later amendment |
| Planning estimates | 6 | Frozen class: conditional scenario. The single value is retrospective judgement |

- **Criterion 6 is not met.** It asks each non-observed value to cite a backtest that permits it under the adoption rules. No model was adopted. Section 11 and the last section of `note.md` say so openly, but `OBJECTIVE.md` is unchanged and no test checks it.
- **Aurora rests on two judgements:** the growth shape and the D180 starting level. The frozen convention starts from settled D150 (18.3) and log growth then gives 20.8 at D210 and 21.8 at D240, not 32.0 and 33.1. Using the official mean is right under the brief, but the backtest never scored a start chosen that way.

## 2. Backtest coverage

| Estimate | Start, lead | Value | Tests at this lead (origins) | Same or later origin | Days past latest tested target |
|---|---|---|---|---|---|
| aurora D210 | D180, 30 | 32.0 | 3 (D60, D90, D120) | 0 | 60 |
| aurora D240 | D180, 60 | 33.1 | 2 (D60, D90) | 0 | 90 |
| dune D240 | D210, 30 | 43.6 | 4 (D90, D120, D150, D180) | 0 | 30 |
| dune D270 | D210, 60 | 44.6 | 3 (D90, D120, D150) | 0 | 60 |
| dune D300 | D210, 90 | 45.5 | 2 (D90, D120) | 0 | 90 |
| dune D330 | D210, 120 | 46.2 | 1 (D90) | 0 | 120 |

Each test at a given lead has its own target, so distinct targets equal tests. **Nothing comparable exists at the same or a later starting age, for any of the six.** Aurora's oldest tested start is D120 and dune's is D180. D90 to D210 says nothing direct about D210 to D330.

### Every test at the same lead

| Estimate | Test | Flat | Log | Production | Market A | Market B |
|---|---|---|---|---|---|---|
| aurora D210 | D60-D90 | -5.6 | -1.3 | +12.4 | -3.1 | -5.6 |
| | D90-D120 | -2.6 | -0.1 | +27.2 | -0.7 | +16.6 |
| | D120-D150 | -2.0 | -0.1 | +32.2 | -0.3 | +23.0 |
| aurora D240 | D60-D120 | -10.5 | -3.1 | +17.9 | -6.1 | +8.7 |
| | D90-D150 | -4.3 | +0.2 | +36.5 | -0.6 | +39.9 |
| dune D240 | D90-D120 | -1.0 | +0.7 | +5.4 | +1.5 | +6.2 |
| | D120-D150 | +0.2 | +1.5 | +7.0 | +2.8 | +8.2 |
| | D150-D180 | -2.2 | -1.3 | +5.7 | +0.2 | +3.7 |
| | D180-D210 | -8.6 | -7.8 | -2.2 | -7.9 | -2.6 |
| dune D270 | D90-D150 | -0.7 | +2.4 | +10.1 | +4.4 | +14.5 |
| | D120-D180 | -2.1 | +0.3 | +8.6 | +2.9 | +11.8 |
| | D150-D210 | -10.9 | -9.3 | +0.4 | -7.9 | +0.9 |
| dune D300 | D90-D180 | -3.0 | +1.3 | +12.2 | +4.6 | +18.1 |
| | D120-D210 | -10.9 | -7.6 | +3.5 | -5.2 | +9.0 |
| dune D330 | D90-D210 | -11.7 | -6.5 | +7.9 | -3.5 | +15.4 |

Other long aurora leads: D60-D150 (90 days) log +4.0, flat -5.7; D50-D150 (100 days) log -3.2, flat -8.6.

### What the pooled error hides

- **Dune has one miss counted four times.** Log misses D210 by 6.5 to 9.3 from every origin. Those four errors correlate 0.95 to 0.99. Log error grows with origin (RMSE 3.5, 4.5, 6.7, 7.8 from D90 to D180), for this reason. Without D210 as a target, log's RMSE is 1.4 and flat's 1.8, against the published 5.1 and 6.8.
- **The miss is largely one user.** Dune's D180-D210 growth is 8.6, or 1.8 without user_07420, who gained 3,760. Log predicted 0.8.
- **Aurora goes the other way.** Log error shrinks with origin (5.4, 3.0, 0.2, 0.1). That favours log, but the two latest origins give three tests, two of them ending at D150.
- **Tests overlap.** In both segments 67% of test pairs share outcome days, and every smaller truth group sits inside the larger. Ten tests are not ten observations.
- **The published errors cover growth only.** Scoring the full value (past starting mean plus growth against the later settled mean) gives aurora 11.0 for log and 13.8 for flat, not 3.8 and 7.2. Dune barely changes (5.0 and 6.9). Aurora's level errors reach -21.9 at D120 because newly settled users moved the mean.

## 3. Decision sensitivity

One change at a time. **The parts overlap, share users and must not be added.**

| | aurora D210 | aurora D240 | dune D240 | dune D270 | dune D300 | dune D330 |
|---|---|---|---|---|---|---|
| Recommended | 32.0 | 33.1 | 43.6 | 44.6 | 45.5 | 46.2 |
| Starting mean, 90% interval | 17 to 45 | 17 to 45 | 20 to 69 | 20 to 69 | 20 to 69 | 20 to 69 |
| Log growth added (90% sampling) | 1.3 (0.7 to 1.9) | 2.4 (1.3 to 3.6) | 1.1 (0.5 to 1.8) | 2.1 (1.0 to 3.3) | 2.9 (1.4 to 4.7) | 3.7 (1.8 to 6.0) |
| Flat / straight line | 30.7 / 35.3 | 30.7 / 40.0 | 42.5 / 46.7 | 42.5 / 50.8 | 42.5 / 54.9 | 42.5 / 59.0 |
| Market A growth | 36.2 | 43.0 | 44.2 | 44.2 | 44.2 | 44.2 |
| Market B growth | 57.4 | none supported | 49.2 | 52.0 | 55.3 | 57.1 |
| Without most influential user | 27.0 | 27.9 | 32.5 | 33.3 | 34.0 | 34.6 |
| Start from chained steps | 26.3 | 27.4 | 39.3 | 40.3 | 41.2 | 41.9 |
| Market C users at target | 0 | 0 | 477 | 217 | 213 | 183 |
| Their own growth since D210 (90%) | - | - | -2.0 (-7.3 to 1.1) | +2.1 (0.8 to 3.7) | +2.5 (0.7 to 4.7) | +2.7 (0.3 to 5.3) |
| The same, without the largest mover | - | - | +0.5 | +1.5 | +1.5 | +1.6 |

- **Measured:** starting-mean sampling error, one-user effects and, for dune, what older users did next.
- **Not identified:** aurora growth past D180; whether newer users will follow older ones; which reference market applies; how often extremes recur.
- **Dune:** the start dominates. Its older users grew about as much as log assumes by D270-D330, which is real support. They are a selected older group, though: those seen at D270 averaged 32.1 at D210, not 42.5.
- **Aurora D240:** growth choice matters. Log gives +2.4 and Market A +12.3, yet their past errors are equal (3.80 and 3.75). The data don't choose between 33 and 43. Market A's own count falls from 6,622 to 648 over that stretch.
- **Market A's flat dune curve** (33.46 from D240 to D330) has been through a never-falls rule, so it can't show a decline.

### Verdict by cell

| Estimate | Verdict | Why |
|---|---|---|
| aurora D210 | Scenario | Log was closer than flat in 3 of 3 tests, but no Market C user is older and the start was never tested |
| aurora D240 | Scenario; weakest on growth | Two tests; equally accurate assumptions differ by 10 |
| dune D240 | Scenario; best covered | Four tests; but 477 users show -2.0, or +0.5 without one |
| dune D270 | Scenario | Three tests; older users' growth agrees with log |
| dune D300 | Scenario | Two tests, one missing by 7.6; older users agree |
| dune D330 | Scenario; weakest on testing | One test, which missed by 6.5; older users agree |

## 4. Policies compared

| | A. Observed only | B. Current | C. Observed plus scenarios |
|---|---|---|---|
| **Enables** | Decisions to D180 (aurora) and D210 (dune) | One planning number to D240 and D330 | Testing a plan against low and high cases at the same horizons |
| **Assumes** | Older users represent newer ones | Also: log growth holds past every tested start | Also: the cases shown are the relevant ones |
| **Risk** | Reader fills the gap with the production line | The number is read as a forecast; aurora D240 could as well be 43 | Reader picks a convenient point, often the midpoint |
| **Criterion 6** | Met | Not met without an exception | Met: no non-observed value is recommended |
| **Would change it** | More mature users | Tests from D180 or later | An adopted model, or 500 users at the next horizon |

**Choice: C.** It keeps everything useful in B and drops only the claim that one case is preferred.

**Strongest argument against C.** For dune the cases nearly agree: flat, log and Market A lie within 2.9 of each other to D300 and 3.7 at D330, and older users' own growth matches. Withholding a number there looks like excess caution, since D210 itself is recommended with a range of 20 to 69. The brief rewards usefulness, and a reader given only "20 to 86" will probably use the midpoint, which is worse supported than log. If B is kept, criterion 6 needs a logged exception, and aurora D240 should go first.

**Range choice under C.** The existing scenario formula also takes in each cell's own interval. Dune D330 would go from 20-73 to -17-120, on 183 users. Based on the D210 start and all growth cases it would be 20-86. Aurora D210 becomes 17-71 because Market B enters. This needs a stated rule, not a choice by appearance (`results/review_a_if_scenario.csv`).

## 5. Business tolerance

| Tolerance | Observed, half-width | Observed, farthest end | Planning, half-width | Planning, farthest end |
|---|---|---|---|---|
| 2 | 6 | 4 | 0 | 0 |
| 5 | 16 | 16 | 0 | 0 |
| 10 | 22 | 22 | 0 | 0 |
| 15 | 34 | 32 | 0 | 0 |
| 20 | 36 | 35 | 2 | 1 |
| 30 | 37 | 37 | 6 | 6 |

The published one-user filter on observed cells changes none of these counts. The farthest end is the better measure, because the recommended value is rarely the middle. At 20, aurora D240 passes on half-width (19.9) and fails on distance (23.8).

| Quantity | Answers |
|---|---|
| Interval width | How spread out the range is, wherever the value sits |
| Distance from the recommendation | How far the value could be from an end of its own range |
| Sensitivity to assumptions | How the value moves if a choice changes; no probability |
| Sampling uncertainty | How the mean would vary with other users from the same group |
| Predictive error | How far off the value will prove; only past tests speak to it, and only for growth |

**The summary implies too much** at line 52. "What error is acceptable? ... At ±30, all 43 do" reads a range fit as expected error and puts bootstrap intervals and sensitivity ranges in one count. Dune D330 passes at 30 while its own 90% interval is -17 to 120. Report the two groups separately and say "the stated range fits within".

## 6. Confirmed errors

| # | Where | Problem | Effect |
|---|---|---|---|
| 1 | `research/recommend.py:44` and `research/models.py:37` | The growth rate is not the one backtested. The recommendation uses one fixed group from D7 to the start; the backtest chains steps over changing users | Values: at most 0.5. Evidence: scored with the recommendation's rate, aurora RMSE is 2.1 (not 0.8) at 30 days and 4.8 (not 2.2) at 60; overall 3.4 (not 3.8) |
| 2 | `docs/SUMMARY.md:22`, notebook cells 12 and 18 | 3.8 against 7.2 is error in growth, pooled over short leads and early starts. It reads as error in the estimate | Aurora's full-value error is 11.0 against 13.8 |
| 3 | `docs/SUMMARY.md:38`, notebook cells 24-26 | "Following the same users" describes chained steps over changing users. The 615 users at D180 average 30.7 by definition | Wording |
| 4 | `research/recommend.py:118-123`, `docs/SUMMARY.md:52` | Half-width used as distance; two kinds of range counted together | Table above |
| 5 | `research/recommend.py:86`, `tests/test_recommendation.py:60-62` | Scenario ranges must contain the cell's own interval; planning ranges needn't, and the test skips them | Dune D270-D330 look more certain than D360 partly because of their label |
| 6 | `OBJECTIVE.md:40` | Criterion 6 is unmet, with the exception recorded only elsewhere | Resolved by C, or by a logged exception |

**Misleading, not wrong.** `LEAD = 100` for aurora (`recommend.py:10`) comes from D50-D150. Leads available from D180 are 30, 60, 90 and 120 days, so the working cap is 90, itself tested once (D60-D150). "Within the tested lead" never mentions starting age. The cap doesn't decide any aurora planning cell: the lack of a supported Market A value stops D270.

## 7. What can't be determined

- Aurora's growth past D180, or any error rate for a start at D180 or later.
- Whether dune's jump into D210 recurs; one user made most of it.
- Whether log, flat or Market A growth is right. The tests are too few and too dependent to rank them.
- Whether newer users will match the older ones behind these numbers.
- A probability for any planning or scenario range.
