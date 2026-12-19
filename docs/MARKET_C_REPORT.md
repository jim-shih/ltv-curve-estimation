# Market C | From user histories to LTV decisions

**Decision.** Use 37 of 136 segment and horizon means as historical references. Report 13 more for context, show scenarios for 40 and leave 46 unavailable. No extrapolated point qualifies for recommendation. Avoid ranking acquisition sources by their observed averages.

A decision to stop acquiring cobalt users could look obvious at D150. The average is −37.8. Cap both tails at the 0.5th and 99.5th percentiles and the same 643 records average +14.7. Before acting on either number, we need to know who entered the average, why value changed and whether the same process is likely to recur.

## 1. Define the population before choosing a model

The [data dictionary](DATA_DICTIONARY.md) identifies eight acquisition segments among 15,338 first-time depositors. The aliases correspond across markets. We cannot tell whether they represent channels, campaigns or products.

| Decision | Quantity needed | Information available |
|---|---|---|
| Acquire a customer | Mean cumulative value per acquired user in the segment by day h | Segment and earlier cohorts |
| Update an existing customer's estimate at D30 | Expected additional value after D30 | Their D7, D14, D20 and D30 history |
| Plan for the market | Segment means weighted by expected acquisition shares | Requires future weights and assumptions for groups without reliable means |

The assignment asks for segment curves. At each horizon h, only users with at least h days observed contribute. Later columns may contain partial or carried-forward values. Using the observed mean for future acquisitions assumes comparable cohorts. A D30 behavioural feature is unknown when acquiring a customer.

**A change in market mix.** Dune accounts for 14.1% of 5,915 users observed for at least 120 days but only 0.62% of 5,935 arrivals in the latest 60 days. Even if segment means remain constant, a different mix can change the market mean. The file cannot distinguish a change in strategy from a change in coverage. It also cannot establish that recent dune users are less valuable. Use [target acquisition weights](../results/mechanism_a_weights.csv) when available. Treating missing segments as zero or dropping them would change the question.

## 2. What the records reveal

We see cumulative VTD at 17 ages. An unchanged balance could reflect no events, offsetting events or recording delays. The last interval with a change cannot identify a login or churn date. Movement size does not identify stakes or transaction counts. A negative change does not identify a withdrawal. These questions require session records and timestamped transactions, settlements and corrections.

Changes become scarce near the snapshot. The cause of the roughly 13-day gap is unknown. Official averages use the assignment's eligibility rule. Behavioural comparisons and backtests allow an additional 13 days. This also changes the population, so it cannot isolate a recording delay.

## 3. Does the mix of users explain segment differences?

Dune starts higher and cobalt users change more frequently early on. In the four largest segments, D120 means with the extra 13 days are 38.4 for aurora, 32.3 for dune, −4.9 for borealis and −6.8 for cobalt. The official aurora D120 value is 31.9. The populations differ.

Group users by the number of D7–30 intervals with a change. For D30–120, the 1,635 eligible aurora users in the buffered comparison gained 23.39 on average. The four segments pooled gained 1.68. The gap was 21.71.

- Applying pooled group shares to aurora's group means gives 22.62. Changing only the weights moves the mean by 0.77.
- Splitting the interaction equally between group shares and group means attributes 0.39 to composition and 21.32 to differences within groups. The main notebook recomputes this split.

Both calculations leave most of the gap unexplained by early change counts. A few large changes dominate the residual. This is a descriptive [decomposition](../results/mechanism_a_decomposition.csv). It cannot identify a channel effect. The largest D120 gap was about 45 VTD, below the estimated 52–83 needed for reliable detection under the study assumptions. The evidence supports neither a stable ranking nor equality. See the [population profiles](../results/mechanism_a_profile.csv).

## 4. How a single user affects five decisions

Eight users crossed ±5,000 at eligible horizons. Six already stood out in amount at D30. Two looked ordinary. This retrospective screen identifies records to audit. It cannot reliably flag all future extremes.

| Case | Observed path | Implication |
|---|---|---|
| Case 5 | +3,132 at D30, later +11,052 | High early value can persist |
| Cobalt, Case 6 | +2,252 at D30, −9,392 at D120, −29,014 at D150 | Similar early levels can lead in opposite directions |
| Borealis, Case 4 | +41 at D50 followed by a fall of about 27,698 | Early balance screening can miss large jumps |
| Dune, Case 8 | +2,993 throughout D7–30, +7,011 by D210 | No early change can coexist with high value |

**Cobalt D150.** The same observation drives several results. Each user enters the mean once.

| Diagnostic | Effect of Case 6 |
|---|---|
| Level | −37.8 with the user, +7.3 without |
| Paired D120–150 growth | −29.0 with the user, +1.5 without |
| Composition | At the same D120 value, the contribution moves from −10.7 to −14.6 when the denominator falls from 874 to 643 |
| Sampling uncertainty | The 90% bootstrap interval runs from about −128 to +21. Its width falls to about 44 without this user |
| Illustrative log extension | A further 30 days gives −40.3 with this user and +7.4 without. Neither is adopted |

These results share a source of uncertainty. In resamples of 643 users, about 37% omit this record and 26% include it at least twice. These are resampling probabilities. The recurrence rate in new customers is unknown. The user has 160 days observed and misses the buffered cutoff of 163. The buffered average rises to +6.6. Choosing the more favourable result would hide a population change.

[Case histories](../notebooks/data_generating_process.ipynb) · [Influence by horizon](../results/mechanism_b_influence.csv)

## 5. Separate the frequency, direction and size of changes

Mean growth equals the share gaining times the average gain, less the share losing times the average absolute loss. Both shares include unchanged users in their denominator. Each change measures a net result across an interval.

For the same 1,170 aurora users observed at least 163 days, the [equal-length windows](../results/mechanism_b_windows.csv) give the following results.

| Window | Gain share | Mean gain | Loss share | Mean loss magnitude | Net per user |
|---|---:|---:|---:|---:|---:|
| D30–60 | 18.38% | 44.19 | 5.21% | 34.11 | +6.34 |
| D60–90 | 12.48% | 38.26 | 4.70% | 71.12 | +1.43 |
| D90–120 | 12.74% | 42.77 | 2.99% | 107.05 | +2.24 |
| D120–150 | 11.71% | 40.21 | 2.91% | 91.68 | +2.04 |

Losses affected fewer users, yet their contribution per acquired user rose from 1.8 to 2.7. Gains contributed 8.1 initially and 4.7 later. Across the four largest segments the share changing fell from about 22% to 14%. We cannot tell whether users left, acted less frequently or had offsetting transactions.

Among 4,875 users observed at least 133 days, 10% of those with no early change moved later, compared with 88% of those changing in all three early intervals. Among later movers, the proportions ending ahead were 87% and 70%. The highest early movement group contained 587 users and accounted for 76.6% of later absolute movement, including 115 of 138 large gains and 49 of 78 large losses of at least 100 VTD. Absolute movement is not revenue.

| D30–120 outcome | Reduction in individual squared error using early change count |
|---|---:|
| Any change | +37.4% |
| Log of one plus absolute movement | +43.4% |
| Absolute movement | −0.6% |
| Net growth | −6.6% |

The [test](../results/validation_out_of_sample.csv) learned from older users and scored 2,486 newer users relative to the older segment average. The log scale reduces the penalty for large misses. The improvement disappeared in original units. We retain the behavioural explanation but do not use the grouping to estimate mean net growth.

## 6. How much of the curve reflects changing membership?

Restrict the starting mean to users eligible at the end. The shift at the starting date measures composition. The subsequent change measures growth for that matched group.

| Window | Official change | Matched growth | Composition |
|---|---:|---:|---:|
| Aurora D7–180 | +28.16 | +22.52 | +5.64 |
| Aurora D90–120 | +7.16 | +1.98 | +5.17 |
| Aurora D120–150 | −4.46 | +2.81 | −7.27 |
| Dune D210–240 | −6.34 | −2.04 | −4.31 |

Figures are rounded separately. The matched group differs by row. About four fifths of aurora's D7–180 rise came from growth among 615 users reaching D180. Yet its D120 peak partly reflects a user worth +19,519 observed for only 134 days. This user was ineligible at D150. There is no evidence they churned.

Adding successive matched changes to the D7 mean gives 25.1 at D180 versus the official 30.7. Each step uses a different group. This is a [composition sensitivity](../results/mechanism_c_composition.csv), not a new-customer estimate.

Dune's 643 users averaged 42.5 at D210. The 477 already at D240 averaged 38.2 at D210 and 36.2 at D240. Adding the buffer changes paired growth from −2.04 to +0.65. These observations challenge the starting level but cannot rule out a growth shape.

## 7. Preprocessing changes the business question

| Cobalt D150 treatment | VTD | Interpretation |
|---|---:|---|
| Raw mean | −37.8 | Multiplied by 643, the unrounded mean recovers the total of about −24,337 |
| Omit the most influential user | +7.3 | Sensitivity to one observation |
| Cap each tail at 0.5% | +14.7 | Implied total about +9,471 under artificial limits |
| Trim 0.5% from each tail | +12.0 | Mean among retained users |
| Median | +4.7 | Middle observation |
| Running maximum | +14.1 | Earlier peaks override subsequent declines |

Keep negative and unchanged values. Correct documented errors when transaction evidence becomes available. The 500-user threshold and sign check address support and direction. They cannot guarantee precision. See [treatment comparisons](../results/mechanism_b_preprocessing.csv).

## 8. What would each model require?

Expected growth equals the probability of a net change times the signed mean among those changing. For aurora the final 30-day window's change probability was 0.62 times the first window's.

- Constant growth would require the mean per changing user to rise to 1.6 times its earlier level. The data provide little support.
- Log growth requires a ratio of about 0.52. The observed ratio matches, but its interval spans roughly 0 to 1.2.
- An early burst followed by steady growth after D60 also fits. At D240 it gives 36.6 versus 32.7 for log growth. Distinguishing the shapes could require about 900–13,900 buffered observations under alternative historical volatility assumptions. Aurora currently has none. This [power calculation](../results/mechanism_c_shape_separation.csv) is not an adoption threshold.
- Recombining group means with their own sample shares returns the original mean. Borrowing information requires credible stability across cohorts or segments, especially in the tails.

Across 37 overlapping [historical tests](../results/e1_summary.csv), RMSE was 11.2 for flat, 13.8 for log, 26.5 for linear and 28.2 for production. A counterexample is aurora's [increment comparison](../results/x1_anchored.csv), where log scored 3.8 against 7.2 for flat and 3.75 for Market A. Increment accuracy cannot remove starting-level uncertainty.

No growth method passed the frozen rules. The latest test origins were D120 for aurora and D180 for dune. Current extensions would start at D180 and D210. Dune's only 120-day test ran from D90 to D210. The six previous point estimates remain withdrawn.

Use A/B only where both endpoints are observed, available and supported by at least 500 FTDs. The supplied curves are already smoothed. Other A segments fitted about as well, so the shared alias alone offers limited evidence of transferability. Aurora D210 cases are 31 if flat, 32 if slowing, 36 with A and 57 with B. B is a stress case. At D240, A gives 43 and B lacks support. No case has an assigned probability.

## 9. Decisions and next observations

| Segment | Historical reference through | Beyond support |
|---|---|---|
| aurora | D180, 30.7 | Cases through D270, then blank |
| borealis | D50, 4.3 | D60–150 history only. D150 moves from −3.7 to +22.4 without one user. Ranges through D270 |
| cobalt | D90, 11.8 | D120–150 history only. Ranges through D210 |
| dune | D210, 42.5 | One user shifts the mean by 11. Cases through D360 |
| ember | None, 393 users | D7–60 history only, then ranges |
| fjord | None, 361 users | Wide ranges through D330, then blank |
| grove | None, 71 users | Blank throughout |
| harbor | None, 19 users | Blank throughout |

The [136 decisions](../results/recommendation.csv) comprise 37 Observed, 6 Observed, one user sets the sign, 7 Observed, low support, 40 Scenario range and 46 Unavailable. Among the 37, both endpoints of the 90% interval lie within 10 VTD of the observed mean for 22 cells and within 20 for 35. This [precision check](../results/recommendation_tolerance.csv) cannot guarantee future error. Spending decisions also need acquisition costs, the relation between VTD and profit, and risk tolerance.

From the snapshot, 500 users should qualify at borealis D180 in 4 days, dune D240 in 5, cobalt D180 in 19 and aurora D210 in 27. Repeat the sign and precision checks, then revisit after about 13 days. For dune, 25 of the next 502 qualifying users still have only D210 available. Combining their latest eligible values with the 477 D240 values gives 36.5, or 22.6 without one person. Neither is a prediction.

Prioritise transaction audits for the eight extreme cases, reconcile event and recording timestamps, and compare today's cases with newly matured cohorts. Repeated analyses of the same snapshot cannot substitute for that prospective check.

[Summary](SUMMARY.md) · [Main notebook](../notebooks/market_c_ltv.ipynb) · [Decision rules](../PROTOCOL.md)
