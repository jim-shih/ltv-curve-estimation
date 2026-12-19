# Workstream 1: statistical properties and data reliability

**Question.** How reliable is the raw mean in each Market C cell, what drives its instability, and are the extremes real, errors or not identifiable?

**Method.** `research/ws1_statistics.py` (seeded). Cells use the assignment's maturity rule unless marked *settled*, which means `days_observed ≥ n + 13`. Simulations draw from the observed D120 body (four large segments) with Pareto tails beyond the 98th percentile of |V|. "a1.3" means tail index 1.3. Nothing here forecasts.

Status labels: **E** established in the data, **H** hypothesis, **NI** not identifiable.

## F1. Values stop about 13 days before `days_observed` does (E)
- **Evidence.** All 824 users with `days_observed` 0-12 have exactly zero value at all 17 horizons. The zero share is 58% at day 13, then 3% at day 14. Separately, in every one of the 17 intervals, no value changes for anyone less than 13 days past the interval's start. The boundary sits at 13-15 days in all 14 intervals with enough recent users to show it.
- **Mechanism (H).** The value extract was cut about 13 days before the snapshot date used for `days_observed`.
- **Competing explanations.** A value-settlement delay, or `days_observed` counted from an earlier event than first value. A real 13-day wait is implausible: 99% of settled users have value by D7.
- **Implication.** A user with `n ≤ days_observed < n + 13` passes the assignment's rule, but their Dn column holds value only up to about day `days_observed − 13`. The supplied rule admits partly observed outcomes.
- **Size.** A median 8% of users in the 43 count-eligible cells are unsettled; the maximum is 83%.

| Cell | Users by the rule | Settled users | Mean by the rule | Settled mean |
|---|---|---|---|---|
| aurora D180 | 615 | 106 | 30.7 | 33.1 |
| borealis D150 | 1,080 | 542 | -3.7 | -28.7 |
| cobalt D150 | 643 | 491 | -37.8 | 6.6 |
| dune D210 | 643 | 553 | 42.5 | 42.3 |

- Aurora D180 and cobalt D150 fall below 500 when settled. Cobalt D150 changes sign only because one user (user_06403, observed 160 days) is unsettled.
- **Falsifiable test.** The data owner confirms the two extract dates. In the data: any change earlier than 13 days would refute it; none exists among 15,338 users.
- **Limitation.** The mean differences are mostly tail noise, so the direction of bias cannot be read from them.
- **Modelling.** Keep the assignment's count, show the settled count beside it, and treat the two cells above as not settled. Backtests that move the snapshot back must apply the same 13 days, or training and truth data will differ.

## F2. The body is narrow and banded; the mean comes from the tails (E)
- **Evidence.** Median VTD stays near 4.6-4.7 from D30 on in aurora, cobalt and dune while means range from -38 to 43. At D30, 49% of users lie within 5% of 1, 2.5, 5, 10 or 15 times a unit of about 0.945. Most users stop moving early: 19-25% change between D30 and D60.
- **Mechanism (H).** Most users make one small, standard-sized deposit, lose it and stop. The small wobble around each band varies by entry date, as a daily exchange rate would.
- **Implication.** The median jumps between bands when the mix shifts slightly, so it exaggerates change. A clipped mean is a better body measure.
- **Modelling.** Body and tail are separate problems. Body stability says nothing about the mean.

## F3. Tails are heavy enough that variance is probably infinite (H, strong)
- **Evidence.** Hill estimates with the top 50-200 users per side: 1.2-1.5 at D7, 1.1-1.4 at D30, 1.0-1.3 at D60, 0.9-1.1 at D120. Every one of these estimates is below 2, and so is every upper 95% limit (highest 1.87). Both signs behave alike. Estimates fall as more users are included, so the exact index is not pinned down.
- **Implication.** Below 2, variance is infinite, the usual √n rule fails and standard errors understate risk. Near 1, the mean itself barely exists; it exists in practice only because balances are finite.
- **Competing explanation.** A lognormal or a capped tail can look like this over the observed range.
- **Falsifiable test.** With many more users, the largest user's share of the sum of squares should shrink toward zero if variance is finite. Today its median is 38% across eligible cells.
- **Limitation.** Pooled across segments; per-segment indices are too noisy.
- **Modelling.** 500 users is a count rule, not a precision rule.

## F4. Very few users decide each mean (E)
- **Evidence.** Of 43 count-eligible cells, 16 are fragile (one user moves the mean over 25% or flips its sign). Removing 3 or fewer users moves 41 of 43 by 25%; none needs more than 4. The standard error exceeds 25% of the mean in 35 cells and 50% in 10.
- Fragile cells by segment: aurora 6 of 11, borealis 6 of 10, cobalt 3 of 10, dune 1 of 12.
- Random halves of a cell typically differ by 31-47% of the mean at D30-D60, outside borealis D60.
- **Modelling.** The protocol's one-user gate is lenient: most cells that pass it fail with two or three users. Report the number of users needed, not just pass or fail.

## F5. The extremes look like a continuous tail, but errors cannot be ruled out (NI)
- **Evidence against simple errors.** Among 1,145 users with |VTD| above 50 there are no exact duplicates and no sign-mirrored pairs. Most extreme users moved in many intervals: user_01782, user_04719, user_02377 and user_09107 accumulated over 7-11.
- **Suspicious cases.** user_04812 was at 41 by D50, then lost 27,698 in one interval (98% of all its movement). user_12686 went from 60 to -9,324 between D90 and D120. user_12986 went from 183 to -4,090 between D20 and D30.
- **Gap test.** Under a Pareto tail, the gap below user_04812 at D60 has p = 0.06. Of 24 gaps tested, the smallest p is 0.007, which does not survive correction.
- **Mechanisms.** A large win paid out by the operator, a bonus or adjustment, or a data error.
- **Not identifiable.** There are no transactions, stakes, deposits or adjustment flags. Two losses near 28,000-29,000 in different segments could be a payout limit or coincidence.
- **Modelling.** No data-based reason exists to delete any user. Show results with and without them.

## F6. No interval is reliable, and the failure depends on tail direction (E within the simulation)
Actual coverage of nominal 95% intervals, n = 2,000:

| Population | Normal | Percentile | Bootstrap-t | m-out-of-n |
|---|---|---|---|---|
| Finite variance (a2.5) | 97% | 96% | 94% | 92% |
| a1.6 | 95% | 92% | 88% | 83% |
| a1.3 | 90% | 85% | 84% | 72% |
| a1.3, gains only | 61% | 63% | 74% | 80% |
| a1.1 | 63% | 56% | 59% | 52% |
| a1.1, capped at 50,000 | 95% | 90% | 87% | 74% |

- More users barely help: at a1.3, coverage is 91% at n = 600 and 90% at 2,000.
- Two-sided tails make normal intervals look good because gains and losses cancel and widths are large. One-sided tails break them.
- **Limitation.** Monte Carlo error is up to 2.2 points. The tail index and cap are assumed, not known.
- **Modelling.** Do not present any interval as a true 95% interval. The protocol's bootstrap is a lower bound; bootstrap-t and m-out-of-n do not fix it.

## F7. Tail-adjusted estimators trade noise for a bias that cannot be measured (E within the simulation)
Median absolute error (bias) for the raw mean, n = 2,000:

| Population (true mean) | Raw | Winsorised 0.5% | Winsorised 0.1% | Winsorised + pooled tail |
|---|---|---|---|---|
| a1.3 (16.7) | 5.5 | 4.0 (-3.8) | 3.9 (-2.6) | 4.6 |
| a1.3, gains only (40.2) | 10.1 | 17.1 (-16.9) | 12.3 (-11.4) | 7.8 |
| a1.1, capped (17.7) | 8.0 | 4.4 (-4.2) | 4.8 (-2.2) | 5.7 |
| a2.5 (12.1) | 1.6 | 1.4 (-0.3) | 1.5 (-0.2) | 1.5 |

- Winsorising wins when gains and losses balance and loses badly when gains dominate. Root-mean-square error is not shown: it is infinite for these raw means.
- **Which case applies?** At D120, users beyond ±100 number 73 gains vs 45 losses in aurora and 50 vs 10 in dune. Borealis (71 vs 48) and cobalt (41 vs 30) have more gains by count but larger total losses. Winsorising would probably understate aurora and dune.
- Borrowing the tail from all segments removes most of the bias, but the simulation assumes segments share one tail, and the counts above suggest they do not.
- **Modelling.** No estimator qualifies as a default. Show raw and adjusted values; the gap between them is itself a finding.

## F8. Newer cohorts differ in the body, in some segments (E for aurora and borealis)
Settled users only, 1,999 permutations, Holm-corrected:

| Segment | D7 clipped mean, older vs newer | D30 clipped mean, older vs newer | Corrected p for trend, D7 / D30 |
|---|---|---|---|
| aurora | 4.88 vs 4.22 | 6.65 vs 6.11 | 0.009 / 0.018 |
| borealis | 4.34 vs 3.70 | 6.14 vs 4.86 | 0.009 / 0.009 |
| dune | 6.68 vs 5.54 | 7.91 vs 7.98 | 0.009 / 1.0 |
| cobalt | 4.54 vs 4.45 | 7.03 vs 7.00 | 1.0 / 1.0 |

- The drift is gradual. Aurora's D7 clipped mean rises from 3.8 (20-35 days old) to 4.9 (90-150 days).
- **Raw means show no significant difference anywhere** (all corrected p ≥ 0.43). That is lack of power, not evidence of stability.
- **Competing explanations.** Changing deposit sizes or campaigns, a changing exchange rate (only about ±4%), or calendar effects. Cohort age and calendar time cannot be separated with one snapshot.
- **Implication.** H3 is rejected for the body in aurora and borealis, so long-horizon means describe older, slightly higher-value users.
- **Modelling.** Compare paired within-user increments (M0b) with the raw mean.

## F9. Monotonic smoothing adds upward bias at the last horizon (E within the simulation)
Bias at the last eligible horizon, by true curve. Unsmoothed bias is under 1 everywhere.

| Segment | Flat: cumulative max / isotonic | Rising 0.1 a day | Falling 0.05 a day |
|---|---|---|---|
| aurora D180 | +8.2 / +5.5 | +4.8 / +3.1 | +12.5 / +8.9 |
| borealis D150 | +11.9 / +10.0 | +7.8 / +6.3 | +15.1 / +12.6 |
| cobalt D150 | +21.0 / +18.5 | +17.6 / +14.8 | +23.6 / +20.7 |
| dune D210 | +6.0 / +4.2 | +1.9 / +1.3 | +12.8 / +8.5 |

- Smoothing can still lower total error where noise is extreme (borealis and cobalt), because it ignores large downward swings. That gain comes from discarding losses.
- **H2 check.** No paired increment interval lies wholly below zero, so H2 is not falsified. But the interval includes zero for all 7 increments that start at D90 or later, and 3-8% of users fall in each interval.
- **Implication.** The last point anchors any extrapolation, so this bias carries forward. The A/B curves contain the same kind of bias, of unknown size.
- **Modelling.** The evidence does not support enforcing monotonicity.

## Corrections to the current protocol
1. The D7 cohort medians (4.57 vs 2.40 and similar) mix in zero-value users created by the lag and band jumps. With settled users, **cobalt shows no cohort difference**; aurora and borealis still do.
2. "Immature columns hold carried-forward values, and from D90 some hold partial accrual" is explained by the lag. Partial accrual appears only in intervals longer than 13 days.
3. The count-eligible cells include unsettled users. Aurora D180 and cobalt D150 are the most affected.
4. "Bootstrap intervals are a lower bound" holds, and the alternatives tested do not repair it.

## Not done
- No per-segment tail index: too few tail users.
- No test of whether segments share a tail beyond the gain and loss counts in F7.
- Coverage was not checked at the sample sizes of the small segments.
