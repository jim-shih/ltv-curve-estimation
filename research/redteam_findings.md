# Red-team findings

Every test here is **post hoc** and exploratory: it was designed after the results were seen. None feeds the adoption decision. Users are removed only in runs labelled as sensitivities. Code: `uv run python research/redteam.py <e1|level|plasmode|e2|e3|e4|e6|e8|classes|lag>`.

**Plasmode** means simulated markets built from Market C's own value changes, user ages and tails, with only the mean growth set by us (100 markets per setting, 200 resamples each, the same growth in all four segments). Simulation error is up to about 5 percentage points.

## Verdicts

| | Conclusion | Verdict |
|---|---|---|
| 1 | No model adopted over flat | Stands with changed wording |
| 2 | Production and linear falsified in aurora and cobalt | Overshoot stands; "falsified" fails |
| 3 | Flat falsified in aurora; slowing shapes survive everywhere | Stands with changed wording |
| 4 | Market A slows, Market B is close to straight | "No common shape" stands; the market description fails |
| 5 | Later growth comes from early-active users; dune value per active user falls | Stands with changed wording |
| 6 | Cohort-aware estimators not proven better | Stands |
| 7 | Segment-level transfer unproven | Stands, on half the evidence claimed |
| 8 | Same adoption decision at every lag | Stands; which shapes survive does change |
| 9 | Intervals not calibrated | Stands with changed wording |
| 10 | Planned classes | Stands with changes |

## 1. No growth model is adopted

**Evidence**
- The decision is firm under the frozen rules. It fails on the point estimate (flat 3.01, log 4.23), so no choice of interval affects it.
- The ranking rests on one person. Without borealis user index 4811 (about -28,000), log beats flat: 1.46 vs 3.06 rescaled, 1.42 vs 2.99 on the original scale. Removing any of the other 39 influential users leaves flat first. Log is still not adopted without 4811, because its interval against flat reaches +0.91.
- Leaving out borealis also puts log first, 1.59 vs 3.55. In aurora and dune log already has lower loss than flat.
- The test has limited power at Market C's tails. With true square-root growth of 10 VTD from D7 to D120, flat still has the lowest loss in 33% of markets and something is adopted in 19%. With 20 VTD the figures are 5% and 56%. With log growth of 10 VTD they are 61% and 7%. With no growth, 86% and 1%.
- For scale, observed paired growth from D7 to D120 is 20.5 in aurora, 14.2 in dune, -1.2 in borealis and -12.5 in cobalt.
- Calibration changes could not have favoured this result. Both loosened criteria make adoption easier, and the point-estimate test was not one of them.

**Would settle it:** more mature users, above all in borealis.

## 2. Production overshoots

**For**
- It is not an artefact of scoring growth instead of level, or of settled users. Average level error is +17.7 to +21.6 VTD under all four combinations of official and settled fit and truth. On official users for both, production is +19.5 with RMSE 22.6; flat is +2.4 with RMSE 13.7.
- Removing any of the 10 most influential users leaves production's interval above zero in aurora (10 of 10) and cobalt (10 of 10). Linear: 10 of 10 and 9 of 10.

**Against**
- The word depends on the interval type. The bias test uses percentile intervals; the loss test uses basic ones. With basic intervals nothing is excluded for production (aurora -9.9 to 38.1, cobalt -14.2 to 43.1) or linear (aurora -0.8 to 16.4, cobalt -9.5 to 39.4).
- Corrected for all 24 model-segment tests, aurora still excludes zero; cobalt does not.
- The size depends on one user: without 4811 the average error falls from +22.0 to +11.8.
- Part of the error is the running maximum, which lifts the base before any extrapolation: 26.5 of 37.7 in borealis, 6.2 of 20.8 in aurora, about 1 in cobalt and 0.1 in dune.

**Would settle it:** a later snapshot scored once against today's production forecasts.

## 3. Flat in aurora

**Evidence**
- Flat's aurora error is the sturdiest of these results. It excludes zero with percentile and basic intervals, after correcting for 24 tests, and after removing any of 10 users (-5.0 to -6.2).
- It comes from older data. Cutoffs 30 and 60 days back include zero on their own; 90 and 120 exclude it. The 10 aurora cells share users and are not 10 confirmations.
- The test rejects too often. In plasmode markets with no growth, flat is rejected in aurora 6% of the time (nominal 1.25%) and in at least one segment 28% of the time (nominal 5%). The correct model is rejected somewhere in 14-33% of markets.
- At lag 0 flat is not rejected in aurora (error -5.4).
- "Slowing shapes survive everywhere" holds at lag 13 only. At lag 0, sqrt and activity fail in cobalt; at lags 16 and 20, log fails in aurora. Dropping the four-segment correction changes nothing at lag 13.

**Would settle it:** aurora users reaching D180 and D210.

## 4. Growth shape in A and B

**Evidence**
- E2's own criterion is met: at base D150 the best shape among the eight D360 curves is sqrt in four, linear in two, log in one and production in one.
- "Market A slows" describes dune (fitted decay exponent 0.80) and ember (0.42). Aurora (-0.06), borealis (-0.60) and iris (0.18) are straight or speeding up.
- The comparison that holds is relative. B is straighter than A in all four shared segments over each curve's full range, but in three of four when both stop at D210. Four out of four happens by chance 1 time in 8, two-sided.
- Smoothing is an unlikely cause. A running maximum on a simulated sqrt curve moves the share judged linear by about 1 point. Noise matters more: at a user spread of 1,000 VTD, 26% of Market A curves look linear by chance. This assumes independent, normal noise; the true A/B noise is unknown.

**Would settle it:** raw A/B values with standard errors.

## 5. Early-active users

**Evidence**
- The contrast is clear in aurora (+63.9 per user, 23.7 to 122.9) and dune (+25.3, 5.8 to 48.7). In borealis and cobalt the early-active group *lost* value on average (-31.2 and -61.2), with intervals spanning zero. "Growth comes from" is wrong there; "movement comes from" is right everywhere: the group makes 89-98% of absolute change.
- Spillover across D30 does not explain it. Defining activity by D7-20 leaves aurora at +68.6 and dune at +23.4.
- Regression to the mean is not a natural explanation, because users are split on whether value changed, not on its size. The split does select persistently active users, so it is descriptive, not causal. It also covers older users only.
- Dune's fall in value per active user survives a four-segment correction (-27.8, -67.8 to -2.1) and removal of its top user (-17.4, -33.7 to -3.0). It is not visible in D60-90 vs D90-120 (-15.7, -40.8 to 6.8).
- It does not show up as forecast bias: the activity model's mean error in dune is 0.0 (-10.1 to 6.9).

**Would settle it:** the same split on users who mature from now on.

## 6. Cohort-aware estimators

**Evidence**
- Both alternatives have lower loss than the mature mean in the full sample and after each of 40 single-user removals, so the direction is not one person's doing.
- It is one segment's doing. Paired increments win 5 of 5 cells in aurora, 0 of 6 in borealis and 2 of 4 in cobalt. Dune has no cells. The interval runs from -52 to +54.

**Would settle it:** more newly matured users outside aurora.

## 7. Transfer

**Evidence**
- E6's two directions are one test for two of the three methods. Direct and steepness errors are identical in size in both directions, by algebra. "Beats direct in both directions" is therefore a single condition.
- Steepness beats direct at D120-D210 in 3-4 of 4 segments, but loses at D90 (error factor 1.39 vs 1.35).
- The target-market average does differ by direction: 1.42 for A to B and 1.21 for B to A, against 1.26 for steepness.
- Five overlapping horizons and four segments leave about four independent numbers.

**Would settle it:** more shared segments.

## 8. Lag

The adoption result holds at all five lags. The bias results do not (see 3). Production is the exception: it fails in aurora and cobalt at every lag.

## 9. Calibration

**Evidence**
- The 43-76% range mixes two problems. Flat, production and linear miss partly because they are biased. The slowing candidates cover 62-65%.
- The method matters: percentile intervals cover 27-70%, basic ones 43-76%. The harness uses percentile and E8 uses basic, so the two tables are not comparable.
- The 37 cells share users in four segments, so coverage has no useful precision. Aurora's flat coverage is 0 of 10.
- The cleaner evidence is the plasmode: 80% intervals for observed growth cover the known value 68-71% of the time (percentile) and 69-72% (basic).

## 10. Classes

**Too strict**
- Aurora D180 (615 official users, 106 settled) and cobalt D150 (643 and 491) meet the assignment's support rule but appear as scenarios. The official mean is in the table; the class hides that the cell is officially supported.

**Too generous**
- The 120-day lead was tested only in dune. The longest tested leads are 100 days in aurora, 110 in borealis and 70 in cobalt. Aurora D270, borealis D270, and cobalt D210 and D240 go beyond them.
- "Observed estimate" covers very different reliability: 30 of 41 cells are fragile, and 7 have 90% intervals that include zero. Borealis D150 runs from -136 to +43.
- Ember's reference scenarios sit above its own data at D90: Market C -2.5 (-17.0 to 7.7), A 9.7, B 8.4. This is one of four horizons checked, without correction.

Grove and harbor as unsupported: no objection.

## Not tested
- Whether the rules were frozen before the candidates ran; git was off limits, so this rests on the protocol's statement.
- Plasmode markets with different growth in each segment, or with cohort differences.
- The user-removal criterion inside the plasmode. Including it would lower the adoption rates above.
- The cause of the value lag, and the noise in the A/B curves.
