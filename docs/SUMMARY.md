# Market C: recommended VTD curves

**Recommendation.** Use Market C's own observed averages where at least 500 mature users support them and no single user decides the sign: 37 of 136 values. **We recommend no single number beyond the observed data.** No growth method passed our tests, and the starting levels are too uncertain. For aurora and dune we give named growth cases to test plans against.

## What to use, by segment (VTD per user)

| Segment | Use for planning | Beyond that |
|---|---|---|
| aurora | D7 2.6, D30 7.1, D90 24.7, D180 30.7 (17 to 45) | D210 cases: 31 if growth stops, 32 if it slows, 36 like Market A, **57 like Market B**. Cases to D270, then blank |
| dune | D7 14.1, D30 21.0, D90 28.0, D210 42.5 (20 to 69) | D240 cases: 43 to 44, or 49 like Market B. Cases to D360 |
| borealis | D7 2.0, D30 4.5, D50 4.3 | D60-D150 is history only: one user sets the sign (D150 is -3.7, or 22.4 without them). Later values undetermined |
| cobalt | D7 5.1, D30 11.3, D90 11.8 | D120-D150 is history only, for the same reason (D150 is -37.8, or 7.3). Later values undetermined |
| ember | None: 393 users | D7-D60 is history only (D60 is 5.4). Later values undetermined |
| fjord | None: 361 users | Wide ranges to D330; D360 blank |
| grove, harbor | None: 71 and 19 users | Blank |

Brackets show 90% intervals for the past average. All 136 values, with reasons, are in `results/recommendation.csv`.

## How to use the numbers

- **Observed values** are plain averages of users with `days_observed >= n`. Nobody is removed. They describe past users; using them for new users assumes the two are alike.
- **Cases** are "what if" values. They aren't forecasts, none is preferred, and they have no probability.
- **Very wide ranges** in the table mean "undetermined". Don't plan on their midpoint.

## Why we stop at the data

- **Aurora:** nobody has been observed past day 200. Two growth assumptions that fitted the past equally well give 33 and 43 at D240.
- **Dune:** users who went on to D270 or later grew only 2 to 5 VTD after D210, so growth is a small question. The level is the large one: D210 is 42.5, or **31.7 without one user**. The 477 users who have already reached D240 average 36.2.
- **Past tests don't reach this far.** The latest started at D120 for aurora and D180 for dune. Today's forecasts would start at D180 and D210.

## Why Markets A and B are only cases

- Market A's past growth was close to aurora's and dune's, but did no better than Market C's own curve. Other segments from Market A fitted about as well.
- Market B grew far faster than aurora and dune did. It is a stress case, not an expectation.
- Ember and fjord are too small to test either market.

## Differences from the production method

It overshot past values by 22 VTD on average, or 12 without one user. Its "never falls" rule would also turn cobalt's D150 from -37.8 into 14.1. We keep it in the table as a baseline only.

## Main risks

| Risk | Size |
|---|---|
| One extreme user | Moves cobalt D150 by 45 VTD, borealis D150 by 26 and dune D210 by 11 |
| Newer users may be worth less | Giving them equal weight at early ages puts aurora D180 at 25.1, not 30.7 |
| Early activity predicts how much value moves, not which way | It explains the uncertainty but can't reduce it |
| Values seem to stop about 13 days early | Under 1 VTD to D30; small next to sampling error after that |

## When to refresh

Days from the snapshot until existing users reach 500. Add about 13 days for values to fill in.

| Next horizon | Days | What to expect |
|---|---|---|
| borealis D180 | 4 | Still unusable if one user sets the sign |
| dune D240 | 5 | Likely near 36, **below** today's D210. That would be mostly a change in who is counted |
| cobalt D180 | 19 | Still unusable if one user sets the sign |
| aurora D210 | 27 | First real check of the growth cases |

**Change the recommendation if** a new horizon reaches 500 users and its sign holds without any one user, an extreme user proves to be an error, or newer aurora users fall clearly behind older ones.

## Questions for the business

1. **How precise must a value be?** The 90% interval stays within 10 VTD of the value for 22 of the 37, and within 20 for 35.
2. **Are the 8 users beyond ±5,000 genuine?** Checking them would do more than any model.
3. **Why do values stop 13 days early?**
