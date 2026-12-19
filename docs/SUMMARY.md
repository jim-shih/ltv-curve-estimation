# Market C: recommended VTD curves

**Recommendation.** Use 37 of 136 historical means with at least 500 mature users and no single user deciding the sign. **Beyond support, use scenarios only.**

## What to use, by segment (VTD per user)

| Segment | Recommended reference values | Beyond that |
|---|---|---|
| aurora | D7 2.6, D30 7.1, D90 24.7, D180 30.7 (17 to 45) | D210 cases: 31 if growth stops, 32 if it slows, 36 like Market A, **57 like Market B**. Cases to D270, then blank |
| dune | D7 14.1, D30 21.0, D90 28.0, D210 42.5 (20 to 69) | D240 cases: 43 to 44, or 49 like Market B. Cases to D360 |
| borealis | D7 2.0, D30 4.5, D50 4.3 | D60-D150 is history only: one user sets the sign (D150 is -3.7, or 22.4 without them). Then undetermined |
| cobalt | D7 5.1, D30 11.3, D90 11.8 | D120-D150 is history only, for the same reason (D150 is -37.8, or 7.3). Then undetermined |
| ember | None: 393 users | D7-D60 is history only (D60 is 5.4). Then undetermined |
| fjord | None: 361 users | Wide ranges to D330; D360 blank |
| grove, harbor | None: 71 and 19 users | Blank |

Brackets show 90% intervals for the past average. All 136 cells are in `results/recommendation.csv`.

## How to use the numbers

- Include all mature users and negative values. Applying historical means to new customers assumes comparable populations.
- **Do not rank segments by these averages.** Similar early behaviour can lead to large gains or losses. A market average also needs the expected acquisition mix.
- Cases test assumptions. None is preferred. Ranges include sampling uncertainty but carry no probability. Wide ranges mean the value remains undetermined.

## Why we stop at the data

- **Fewer changes need not mean smaller losses.** Among the same 1,170 aurora users, average growth fell from 6.3 in D30–60 to 2.0 in D120–150. Fewer lost value, but their average loss rose from 34 to 92.
- **The starting level can shift.** Dune D210 is 42.5, or **31.7 without one user**. The 477 already at D240 average 36.2, below all the cases but too uncertain to rule them out.
- **No growth method passed the preset tests.** The latest tests started at D120 for aurora and D180 for dune. Extensions would start later, at D180 and D210.

## Why Markets A and B are only cases

- Market A's past growth was close to aurora's and dune's, but predicted no better than Market C's own curve. Averages can't show whether users are alike.
- Market B grew far faster: a stress case only.
- Ember and fjord are too small to test either.

## Differences from the production method

It overshot past values by 22 VTD on average, or 12 without one user. Its "never falls" rule would also turn cobalt's D150 from -37.8 into 14.1.

## Main risks

| Risk | Size |
|---|---|
| One extreme user | Moves cobalt D150 by 45 VTD, borealis D150 by 26 and dune D210 by 11 |
| Dune's share of acquisitions changed | 14% of users observed 120+ days, but 0.6% of the last 60 days' arrivals. Update market weights before planning |
| The average depends on which users are counted | Aurora fell 4.5 from D120 to D150. Matched users gained 2.8, while the change in who qualified subtracted 7.3 |
| Early changes predict movement better than net value | On newer users, grouping by early change count cut squared error for any change by 37% but raised it for net growth by 7% |
| Values seem to stop about 13 days early | Under 1 VTD to D30; small next to sampling error later |

## Why the choice of model matters

Six of eight extreme users already stood out at D30, but early size did not establish direction. Capping both tails at 0.5% turns cobalt D150 from -37.8 to +14.7. We retain the raw mean and flag the risk.

For aurora D240, slowing growth gives about 33, steady growth after D60 gives 37 and Market A gives 43. No aurora user has reached D240. Use the spread to test decisions.

## When to refresh

Days from the snapshot until 500 users qualify. Recheck about 13 days later.

| Next horizon | Days | What to expect |
|---|---|---|
| borealis D180 | 4 | May still depend on one user |
| dune D240 | 5 | Unknown. The 502 users involved average 36.5 today (25 still at D210), or 22.6 without one user. Not a forecast |
| cobalt D180 | 19 | May still depend on one user |
| aurora D210 | 27 | First observed value to compare with cases |

**Reassess** when support reaches 500, an error is confirmed or newer cohorts differ materially. Recheck sign stability.

## Questions for the business

1. **How precise must a value be?** The 90% interval stays within 10 VTD for 22 of the 37, and within 20 for 35.
2. **Are the 8 users beyond ±5,000 genuine?** Modelling can't tell.
3. **Why do values stop 13 days early?**

Full analysis: `docs/MARKET_C_REPORT.md`.
