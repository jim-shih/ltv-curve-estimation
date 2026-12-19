# Agent B: conditional planning values and evidence from Markets A and B

Post hoc. No growth model passed the frozen rules, and nothing here changes that. A *conditional* value rests on a stated assumption and is not a validated forecast. All figures are raw mean VTD per user. *Official* means `days_observed >= n`; *settled* means `days_observed >= n + 13`.

Code: `research/agent_b.py`. Data: `results/x1_anchored.csv`, `results/x2_small_segments.csv`, `results/agent_b_proposals.csv`.

## Answer

Of the 93 cells below 500 official users, 14 get a conditional value, 33 are scenarios only and 46 are unavailable.

| Segment | Conditional | Scenario only | Unavailable |
|---|---|---|---|
| aurora | D210-D240 | D270 | D300-D360 |
| borealis | none | D180-D270 | D300-D360 |
| cobalt | none | D180-D210 | D240-D360 |
| dune | D240-D360 | none | none |
| ember | D7-D60 | D90-D360 | none |
| fjord | none | D7-D330 | D360 |
| grove, harbor | none | none | all |

## X1: growth taken from A or B

Market C level plus the reference market's later growth, scored on the frozen backtest. RMSE in VTD; every row compares the same cells.

| Segment | Cells | A, in VTD | A, proportional | B, in VTD | B, proportional | Average, in VTD | Average, proportional | Flat | Log | Linear | Production |
|---|---|---|---|---|---|---|---|---|---|---|---|
| aurora | 10 | **3.8** | 5.1 | 23.1 | 14.5 | 11.4 | 9.4 | 7.2 | 3.8 | 13.3 | 24.1 |
| borealis | 11 | 16.8 | not comparable | - | - | - | - | 14.1 | 20.6 | 42.7 | 41.4 |
| borealis without user_04812 | 11 | 4.5 | 5.1 | - | - | - | - | 8.4 | 6.3 | 9.3 | 7.9 |
| cobalt | 1 | 1.1 | 2.5 | - | - | - | - | 0.4 | 1.6 | 3.3 | 3.2 |
| dune | 10 | **4.7** | 5.0 | 10.6 | 9.4 | 6.3 | 6.6 | 6.8 | 5.1 | 7.6 | 7.2 |

Mean error: A in VTD is -2.6 in aurora and -0.8 in dune. B in VTD is +15.3 and +8.5. Flat is -6.2 and -5.1.

**Against the falsification criterion** (RMSE not below flat's, or the result reverses without user_04812):
- **A's growth in VTD:** survives in aurora and dune. Falsified in borealis, where the result reverses without that user. Fails in cobalt, on one cell.
- **A's growth, proportional:** also survives in aurora and dune. In borealis only 5 of 11 cells have a positive level, all from one cutoff, so it can't be used there.
- **B's growth:** falsified in both segments that have it.
- **Average of A and B:** falsified in aurora. In dune it beats flat by 0.5 in VTD and 0.3 proportionally, and is worse than A alone.

**How much this is worth**
- The 32 cells are not 32 tests. Each segment has four overlapping cutoffs on the same users, and at most five target horizons. Treat it as one case per segment, so two useful cases.
- In user resamples, A's growth beats flat in 99.7% for aurora but only 77% for dune.
- A barely differs from log growth (3.75 vs 3.80, 4.7 vs 5.1). The evidence supports modest, slowing growth. It does not show that segment A specifically carries over.
- A was picked over B after seeing this result.
- Targets end at D150 for aurora and D210 for dune. The proposals all lie beyond that.

## X2: ember and fjord against A and B

| Segment | Horizon | Users | Market C | A | B | C minus A, 90% | C minus B, 90% |
|---|---|---|---|---|---|---|---|
| ember | D7 | 393 | 3.4 | 2.3 | -0.3 | -0.7 to 2.9 | 1.9 to 5.5 |
| ember | D60 | 380 | 5.4 | 7.6 | 6.1 | -8.1 to 3.1 | -6.6 to 4.6 |
| ember | D90 | 291 | -1.9 | 9.7 | 8.4 | -21.6 to -3.6 | -20.3 to -2.3 |
| ember | D120 | 190 | -1.0 | 12.7 | 11.0 | -28.9 to -1.2 | -27.2 to 0.5 |
| fjord | D7 | 350 | -0.1 | - | 6.0 | - | -12.3 to -0.2 |
| fjord | D30 | 293 | 11.0 | - | 12.1 | - | -10.3 to 8.6 |
| fjord | D60 | 195 | 30.1 | - | 12.1 | - | -11.1 to 60.4 |

**Against the criterion:** every one of the 25 comparisons fails it.
- The interval is wider than the reference in all 25, so agreement means nothing.
- It also excludes zero in 7: ember D40, D90 and D120 against A, ember D7 and D90 against B, and fjord D7 and D20.
- Ember's D90 gap shrinks from -11.7 to -7.6 (A) and from -10.4 to -6.4 (B) without its most influential user, but stays negative.
- Fjord's D60 mean of 30.1 falls to 8.6 without one user worth 4,195.

So the test is mostly too noisy to contradict anything, yet where it does speak after D60 it says ember is *below* A and B. That rules out using A or B as ember's value. These intervals are probably too narrow and the comparisons overlap, so this is a warning and not proof.

## A and B reference values

No mark: observed with 500 FTDs or more. `*` observed, under 500. `†` extrapolated by the production method. `·` missing.

| Segment | Market | D7 | D14 | D20 | D30 | D40 | D50 | D60 | D90 | D120 | D150 | D180 | D210 | D240 | D270 | D300 | D330 | D360 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| aurora | A | 1.4 | 2.2 | 2.9 | 4.0 | 5.3 | 6.0 | 6.6 | 9.1 | 11.0 | 12.8 | 13.2 | 18.6 | 25.5 | 25.5† | 27.1† | 29.6† | 32.2† |
| aurora | B | 3.7 | 6.3 | 8.5 | 11.5 | 18.9 | 22.3 | 22.3 | 22.3 | 41.5 | 66.5 | 85.0 | 111.7 | 112.9† | 127.6† | 142.3† | 156.9† | 171.6† |
| borealis | A | 1.1 | 1.9 | 2.6 | 4.0 | 5.2 | 6.3 | 7.5 | 10.7 | 12.6 | 14.8 | 19.2 | 21.1 | 29.2 | 45.3 | 45.3† | 45.3† | 46.5† |
| borealis | B | 0.2* | 6.6* | 6.6* | 6.6* | 6.6* | · | · | · | · | · | · | · | · | · | · | · | · |
| cobalt | A | 2.4 | 3.4 | 4.2 | 4.8 | 6.6 | 6.8 | 7.6 | 10.8† | 13.7† | 16.6† | 19.5† | 22.5† | 25.4† | 28.3† | 31.2† | 34.1† | 37.0† |
| cobalt | B | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · |
| dune | A | 7.7 | 10.9 | 12.7 | 14.6 | 16.5 | 17.4 | 20.6 | 23.6 | 26.2 | 28.8 | 31.2 | 31.8 | 33.5 | 33.5 | 33.5 | 33.5 | 33.7 |
| dune | B | 8.2 | 11.8 | 13.4 | 18.1 | 19.5 | 22.3 | 25.4 | 32.5 | 39.7 | 47.7 | 53.6 | 59.5 | 66.2 | 69.0 | 72.3 | 74.2 | 82.7 |
| ember | A | 2.3 | 3.6 | 4.3 | 5.7 | 7.2 | 7.6 | 7.6 | 9.7 | 12.7 | 15.0 | 17.6 | 19.8 | 21.4 | 23.1 | 23.1 | 23.1 | 23.1 |
| ember | B | -0.3 | 1.5 | 1.8 | 2.8 | 3.2 | 4.6 | 6.1 | 8.4 | 11.0 | 15.2 | 17.3 | 17.3 | 18.7 | 22.6 | 25.7 | 30.2 | 31.4 |
| fjord | A | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · |
| fjord | B | 6.0 | 6.0 | 12.1 | 12.1 | 12.1 | 12.1 | 12.1 | 41.7 | 55.8 | 60.3 | 68.0 | 68.0 | 68.0 | 68.0 | 68.0 | 68.0 | 147.2 |
| grove | A | 4.8* | 5.3* | 5.8* | 6.1* | 7.5* | 7.9* | 8.3* | 9.7* | 13.9* | · | · | · | · | · | · | · | · |
| grove | B | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · | · |
| harbor | A | 13.0* | 46.7* | 56.1* | 56.1* | 56.1* | 72.2* | 72.2* | 72.2* | 140.4* | 140.4* | 140.4* | 177.6* | 201.5* | 310.1* | 310.1* | 310.1* | 310.1* |
| harbor | B | 12.2 | 12.9 | 12.9 | 12.9 | 14.6 | 20.5 | 20.5 | 28.9 | 38.2 | 47.7 | 69.1 | 94.0 | 94.0 | 94.0 | 110.8† | 121.6† | 132.4† |

Fjord's B curve is the same from D180 to D330, then jumps from 67.96 to 147.19 at D360 on 549 users. The supplied curves can never fall, so the flat stretch may hide declines. One large winner could explain the jump, but the data can't show it.

## How much the starting level matters

| Segment | Official level | Settled level | Difference | A's growth, next 60 days |
|---|---|---|---|---|
| aurora | 30.7 (D180, 615 users) | 18.3 (D150, 1,170) | 12.4 | 12.3 |
| borealis | -3.7 (D150, 1,080) | -28.7 (D150, 542) | 25.0 | 6.3 |
| cobalt | -37.8 (D150, 643) | 6.6 (D150, 491) | 44.4 | no reference |
| dune | 42.5 (D210, 643) | 42.3 (D210, 553) | 0.2 | 1.6 |

- The level matters as much as growth in aurora and far more in borealis and cobalt.
- In aurora the gap comes from *which users* count, not from cut-off records. Users with 150-162 days average 66.5 at D150; those with 163-179 days average 6.7.
- One user sets the level in borealis (22.4 without them, -3.7 with) and cobalt (7.3 vs -37.8).
- I anchor on the official level because the assignment defines maturity that way. The settled alternative is in the CSV.

## Market C's own growth after the last supported horizon

Change for the same users, official maturity, under 500 users. **I computed this after X1 as a descriptive check. It was not registered, and it is not used to set any value.**

| Segment | To | Users | Market C growth, 90% | A | B |
|---|---|---|---|---|---|
| dune, from D210 | D270 | 217 | 2.1 (0.8 to 3.7) | 1.6 | 9.5 |
| dune, from D210 | D360 | 116 | 4.5 (1.2 to 8.4) | 1.8 | 23.1 |
| borealis, from D150 | D210 | 373 | 10.5 (3.1 to 19.2) | 6.3 | - |
| cobalt, from D150 | D210 | 167 | 1.9 (-0.2 to 4.3) | - | - |

In dune, Market C's oldest users grew much like A and far less than B. They are early arrivals and may not represent later ones.

## Methods compared

| Method | Judgement |
|---|---|
| Market C history | First choice wherever it exists, including ember to D60 |
| Flat | Undershoots by 5 to 6 VTD in aurora and dune. A fair lower case, and adequate for cobalt's growth |
| Log | As good as A's growth in aurora and dune. Needs no reference, but has no data behind it past the tested horizons |
| Sqrt | Worse than flat overall on the frozen backtest (17.9 vs 11.2 RMSE) |
| Straight line, production | Worst. Both overshoot |
| A or B, proportional | Unusable at zero or negative levels. At aurora's 30.7 it would turn A's D180-D240 growth of 12.3 into about 29, because Market C starts 2.3 times higher |
| A, in VTD | Simplest option that works at any level and passes X1 in aurora and dune |
| Average of A and B | Hides a disagreement and scores worse than A |

## Proposals by segment

Conditional ranges run from the 90% lower limit of the starting level with no growth to the upper limit plus A's growth. Ember's is the plain 90% interval. Scenario ranges are the lowest and highest point estimates and leave out sampling error. All are probably too narrow.

**aurora: conditional D210-D240.** Official D180 mean plus A's growth.
- D210: 36.2 (18.1 to 50.2). D240: 43.0 (18.1 to 57.0).
- From the settled level instead: 24.1 and 30.9. With B's growth: 57.4 at D210, above the range.
- D240 is weaker. A's growth speeds up just as its users fall from 6,622 to 648.
- D270 is scenario only (18.3 to 43.0), since A is extrapolated from there.

**borealis: scenario only D180-D270.** The level's sign is unknown: its 90% interval is -56.7 to 34.5.
- D180: -28.7 to 0.7. D270: -28.7 to 26.8.
- D180 has 496 users and an official mean of -26.4. It misses the threshold by four users, but passing it would not make the mean reliable.

**cobalt: scenario only D180-D210.** Little growth is plausible, but the level is either -37.8 or 6.6. A's curve stops being observed at D60.

**dune: conditional D240-D360.** Official D210 mean plus A's growth.
- D240: 44.2 (20.7 to 70.3). D360: 44.4 (20.7 to 70.5). With B's growth, D360 is 65.7.
- D360 is 150 days ahead and the longest lead tested is 120. It is the weakest of the five.
- D240's official mean is 36.2 on 477 users. The difference is mainly who is included, as the same users changed by only -2.0.

**ember: conditional D7-D60, scenario only after.**
- D7-D60 use Market C's own mean: 3.4 at D7 (1.6 to 5.2), 5.4 at D60 (-0.7 to 10.7). At least 97% of ember's users are included, and the intervals are narrower than in many supported cells. They still miss the 500 rule.
- By D90 only 291 of 393 users remain, so the mean no longer covers the same group.
- D360: -1.0 to 31.4. A and B's own values are 23.1 and 31.4; added to Market C's D120 mean, their growth gives 9.4 and 19.4.

| Option for ember and fjord | Judgement |
|---|---|
| A or B's own value | Contradicted by ember's D90 mean. Unchecked for fjord |
| Anchored on Market C's early mean | Lower and more consistent for ember. For fjord it starts from a mean set by one user |
| Blank as a recommendation, with the range shown | **Chosen** |

**fjord: scenario only D7-D330, D360 unavailable.** One reference market, a Market C mean set by one user, and a D360 reference that doubles in one step. D330: 30.1 to 86.0.

**grove: unavailable.** 71 users, and A never has more than 113.

**harbor: unavailable.** Market B is supported to D270, but 19 users can't show whether it applies. Market C's D7 mean is -18.1, or 2.9 without one user; B's is 12.2.

## Strongest argument against these proposals

The conditional aurora and dune values add a small growth figure to an uncertain level. In dune the growth is under 2 VTD and the range is 50 wide, so "hold the last value" would say nearly the same with one less assumption. Choosing A over B also followed from seeing X1, on what amounts to two cases. If B is right, dune's D360 is understated by about 21.

A's growth is kept because flat undershot in both segments. A reader who prefers flat loses little in dune (2 VTD) and more in aurora (12 at D240).

## Not determined

- Whether B's steeper growth will appear in Market C later. No Market C data covers aurora after D180.
- Whether the largest wins and losses are genuine.
- Whether A's late growth in aurora is real or comes from its shrinking sample.
- Whether the business accepts under 500 users for ember, or ranges this wide.
