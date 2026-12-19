# Workstream 2: mechanisms and cross-market transfer

**Question.** How does value build up over time in Market C, and which patterns, if any, carry over from A and B?

**Method.** User-level decomposition in Market C, then A/B comparisons restricted to observed cells with at least 500 FTDs. "Strict" means `days_observed >= n + 13` (finding 1). Intervals are 95%: Wilson for shares, 2,000 user resamples for means. Code: `research/ws2_mechanisms.py`. No forecasting model was fitted.

**Reading the test results.** Many comparisons were run without multiplicity correction. Findings 1, 3 and 4 were noticed in the data and then measured on the same data.

## What the data can identify

| Field | Identifies | Does not identify |
|---|---|---|
| C: `vtd_dN` | Net value by age, and its changes | Deposits, withdrawals, bets, sessions |
| C: `days_observed` | Cohort age | Calendar effects separately from cohort effects |
| C: `segment` | Group differences | Why groups differ |
| A/B: `vtd`, `ftd_count` | Smoothed mean curve, users per horizon | User spread, activity, retention, standard errors |

**Activity proxy.** A user is "active" between two horizons if VTD changed. This misses activity that nets to zero, so it understates true activity. It is not retention. Longer intervals catch more activity, so only equal windows are compared.

## 1. Values stop about 13 days before the snapshot

- **Evidence.** Among users 0-12 days past a horizon, 0 of 12,487 user-intervals show a change. Among those 13-25 days past, 939 of 10,542 do. The first change falls 13-15 days past the horizon in all 11 intervals from D7 to D210. Separately, D7 value is zero for all 824 users with `days_observed` of 0-12, for 58% at 13, and for 3% or fewer from 14 on.
- **Status.** Established as a pattern. Its cause is not identifiable.
- **Mechanism.** The value feed ends before the snapshot date. **Competing:** `days_observed` starts about 13 days before value can accrue. Both give the same correction.
- **Implication.** Recorded VTD for a user is V(min(n, days_observed − 13)), so users with n ≤ `days_observed` < n+13 are truncated at Dn.
- **Size.** The median eligible cell has 8% truncated users; aurora D180 has 83%. Requiring full maturity drops two cells below 500: aurora D180 (615 → 106) and cobalt D150 (643 → 491). 389 users counted at D7 have a D7 value of zero for this reason.
- **Test.** Ask the data owner for the value cut-off date. Within the data, the claim fails if any user under 13 days past a horizon shows a change.
- **Limitation.** The effect on means is buried in tail noise. Cobalt D150 moves from -37.8 to 6.6, which reflects which users are included, not truncation bias.
- **Modelling.** Keep the brief's rule as the official count. Report strict counts beside it, and do not call aurora D180 or cobalt D150 fully mature. Use strict maturity for any age-based analysis.
- **Corrects the protocol.** Section 1 says immature columns are carried forward, with partial accrual from D90. One lag explains both: partial accrual can occur at any horizon, but gaps shorter than 13 days never show it.

## 2. Small values are round local amounts, converted at a daily rate

- **Evidence.** For each of 96 `days_observed` values, a unit was fitted on half the users and scored on the rest. On average 17.5% of nonzero D7 values sit on a round grid (1, 2.5, 5, 10...) times that unit, against 0.08% using a unit from 30 days away. Units range from 0.927 to 0.971. This explains the medians near 2.4 and 4.7: about 2.5 and 5 local units.
- **Status.** Grid and daily unit established. Meaning is a hypothesis.
- **Mechanism.** A first deposit of a round amount, fully lost and then left alone. **Competing:** a fixed fee or bonus cost.
- **Implication.** The median tracks common first-deposit sizes, not expected value. A change in unit also moves VTD slightly without any change in behaviour.
- **Test.** Match against deposit records, which are not supplied.
- **Modelling.** Do not use the median to choose between mean forecasts.

## 3. Later value comes from a minority who stay active

- **Evidence.** Of 5,034 users strictly mature at D120, 57% never change after D7 and 28% change after D30. The top 1% by size account for 68% of all absolute change from D30 to D120.
- Activity falls slowly. In a fixed cohort of 2,966 users, the active share per 30 days is 22.3%, 17.3%, 16.0% and 14.1% from D30 to D150. Dune's fixed cohort of 553 falls from 17.7% to 8.9% by D180-210.
- Change per active user has no clear trend, because its uncertainty is far larger than its level.
- **Status.** Slow decline in measured activity is established. The trend in value per active user is undecided.
- **Implication.** Mean increment = P(active) × E[change | active]. P(active) is precise; the second factor carries almost all the uncertainty.
- **Competing.** Fewer users may be active, or the same users may be active less often. The proxy cannot separate these.
- **Test.** Linear growth (H4) needs the second factor to rise as activity falls. A falling mean increment in a larger fixed cohort would reject it.
- **Modelling.** The evidence leans towards slowing growth, against a straight line, but does not prove it for value.

## 4. Activity depends on the user and on recency

- **Evidence.** After an active 30-day window, 66.7% are active in the next; after an idle one, 4.1% are. Among users active in exactly one of two windows, 36.4% are active next if it was the recent one, against 15.9% if it was the earlier one (p < 0.001, 275 users). The gap appears in aurora and cobalt, is not significant in borealis, and is absent in dune.
- Users with any change from D7 to D30 are 36% of the total, and 59% of them are active later, against 10% of the rest.
- In aurora, those early-active users gain 63.5 from D30 to D120 (25.5 to 122.4); the rest gain -0.5 (-1.9 to 0.6). In borealis and cobalt the gain's sign is unclear.
- **Status.** Persistence established. Early activity predicts later **activity** in all four segments, but later **value** only in aurora and dune.
- **Mechanism.** Stable user types plus a tendency to lapse. **Competing:** activity spilling over a window boundary also creates recency dependence.
- **Implication.** If stable differences alone drove activity, the two 36.4% and 15.9% figures would be equal.
- **Test.** Repeat with a gap between windows; spillover would then fade.
- **Modelling.** Early activity is a candidate for splitting users. It cannot repair the tail.

## 5. Cohorts differ, so H3 is rejected for activity

- **Evidence.** Compared at the same age, D30-60, all strictly mature:

| Segment | Older users | Newer users | p |
|---|---|---|---|
| aurora | 23.6% | 15.8% | < 0.001 |
| borealis | 20.7% | 13.4% | < 0.001 |
| cobalt | 25.3% | 23.9% | 0.63 |
| dune (280+ days) | 10.6% | 22.9% | < 0.001 |

- **Status.** Established for activity. Cut-offs were chosen after seeing the data. Effect on mean value is undecided.
- **Mechanism.** Acquisition mix changed over time. **Competing:** season, product or market changes.
- **Implication.** Dune beyond D270 rests on a visibly different cohort, and the direction varies by segment, so no single correction works.
- **Curve effect.** The change in included users adds 4.2, 5.2 and -7.3 to aurora's raw curve at D60-90, D90-120 and D120-150, as large as its same-user change.
- **Corrects the protocol.** The D7 median gap quoted for cobalt (4.39 vs 2.40) disappears under strict maturity (p = 0.93). It holds for aurora and borealis. Dune has only 39 newer users.
- **Test.** Permutation test on activity across several cut-offs, or acquisition dates and campaign data.
- **Modelling.** Build curves from same-user changes as a check on raw means. Do not use dune's D270-D360 users as a check on current cohorts.

## 6. A and B limit what shapes can show

- **Evidence.** Flat steps appear in 7 of 13 supported curves: 10 of 16 in B fjord, 5 of 13 in B harbor, 5 of 16 in A iris. B fjord puts 56% of its growth in D330-360.
- **Status.** Consistent with a maximum-so-far rule holding noisy values. The raw values needed to confirm it are missing.
- **Implication.** Under that rule a flat step hides a fall, and the maximum of noisy values is biased upward.
- **User mix.** A aurora at D240 has 4% of its D7 users. If departing users had averaged 25 less than those remaining, mix alone would explain the whole rise. Aggregates cannot exclude partial effects of this kind.
- **Extraction differs.** Every A segment has identical counts at D7, D14 and D20, while B's fall. A appears to exclude users under 20 days old. Whether the 13-day lag affects A or B is unknown.
- **Modelling.** Do not read single steps. Treat fjord's D360 value as unreliable despite its 549 users.

## 7. C's levels differ from A and B, but its shape is unresolved

- **Levels.** Aurora at D180 is 2.3 times A (1.1 to 3.6) and 0.36 times B (0.18 to 0.56), so it matches neither. Cobalt is about twice A at every shared horizon (D60: 1.0 to 2.9). Dune is compatible with both. Borealis is too noisy.
- **Shape (H5).** All 12 drift tests are undecided. For example, aurora vs A from D30 to D180 changes by 1.32 (0.60 to 2.91), far wider than the ±25% needed.
- **Status.** Aurora and cobalt level differences are supported. H5 is **not supported for any segment**, and is not rejected either.
- **Competing.** Retention, value per active user, user mix, tail luck and smoothing can each produce these gaps.
- **Modelling.** Under the protocol's rules, scaled reference shapes (M3) do not currently qualify for any segment.

## 8. Matching the segment barely helps across markets

- **Evidence.** Growth from D30 to D180:

| Segment | A | B | Error factor using the other market |
|---|---|---|---|
| aurora | 3.27 | 7.38 | 2.26 |
| dune | 2.13 | 2.96 | 1.39 |
| ember | 3.07 | 6.16 | 2.00 |
| iris | 2.82 | 4.32 | 1.53 |

- Typical error is 1.76 with the right segment and 1.80 with a wrong one. At D90 the wrong one does slightly better (1.30 vs 1.35).
- B grows faster in all four, by 1.76 times on average. With that gap removed, the true pairing fits best of 24 at D150, D180 and D210, and the error falls to 1.13-1.21.
- **Status.** Direct transfer fails. A shared segment ordering is a hypothesis from four pairs; the horizons overlap, so they are not separate confirmations.
- **Implication.** Growth looks like market steepness × segment effect. C's steepness is unknown.
- **Test.** Estimate C's steepness from some segments and predict the others. C's noise makes this weak now.
- **Modelling.** Treat A and B as scenarios, with an error factor of about 1.4 to 2.3.

## Transfer summary

| | Patterns |
|---|---|
| Possibly transferable | Segment ordering of growth, after removing market steepness |
| Market-specific | Overall steepness (B above A); value levels for aurora |
| Undecided | C's shape against A or B; any claim about retention or value per active user across markets |

**Can the data separate the mechanisms?** Inside C, activity and value per active user can be separated, though the second is very noisy. Across markets, none of them can, because A and B have no user-level data.

## Not done
- Cell-level intervals reflect heavy-tailed means, so they are probably too narrow.
- The 13-day lag could not be checked past D210: too few users.
- Pseudo-snapshots should use strict maturity. The protocol's plan shifts `days_observed` without a lag, so its past snapshots would hold more complete values than a real extract.
