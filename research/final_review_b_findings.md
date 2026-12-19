# Final review B: cohorts, users past support, Markets A and B

Retrospective diagnostics on data already seen. No new forecasting candidate, no change to the 500-user threshold or the frozen rules. Intervals are 90% bootstrap over users and are probably too narrow.

Run `uv run python research/final_review_b.py` (about 5 seconds, seeded, identical on two runs). Tables: `results/review_b_*.csv`. *Official* means `days_observed >= n`; *settled* adds 13 days.

## Answer

1. **"Following the same users" is wrong.** The figure links steps measured on different users. The 615 users who reached D180 average 30.7 there, which is the official value. The 25.1 is a reweighted estimate for all users.
2. **Dune's users past D210 kept growing, slowly.** They contradict Market B's growth and a straight line. They can't separate slowing growth from Market A's growth. At D240 they also allow no growth.
3. **Dune's level is the weak point.** User_07420 holds 10.9 of the 42.5 at D210. Without them the D330 estimate is 34.6, not 46.2.
4. **Market A adds nothing measurable to Market C's own curve,** and nothing specific to the segment: other segments' Market A curves predict as well or better.
5. **The Market A requirement does almost no work.** It changes one cell, aurora D270.
6. **Aurora's range leaves out Market B (57.4 against a top of 50.1).** That is defensible only if Market B is shown beside it as a stress case.

## 1. Three curves

V(h) is a user's value at h. M(t) is the set of users mature at t.

| Curve | Definition | Describes |
|---|---|---|
| Official | Mean of V(h) over M(h) | Users old enough for each horizon; the set shrinks |
| Chained steps (`same_user_steps`) | Mean of V(7) over M(7), plus for each step the mean of V(h_i) - V(h_i-1) over M(h_i) | All users, **if** later growth is the same for newer and older users |
| Fixed cohort | Mean of V(h) over M(T), one T for every h | One unchanged group |

**Exact identity,** for h0 < h1:

official(h1) - official(h0) = [mean over M(h1) of V(h1) - V(h0)] + [mean of V(h0) over M(h1) - mean of V(h0) over M(h0)]

- The first part is change within the same users. The second is change in who is eligible. It equals the share now too young × (mean of those who stay - mean of those too young), both at h0.
- Official minus chained equals the sum of the eligibility parts of every step.
- At h = T the fixed cohort equals the official mean.
- All hold numerically to 1e-13.

**Replacement wording**
- Notebook section 6: "Adding up step-by-step changes, where each step uses everyone old enough for that step, gives a second view. The users differ between steps. It estimates the average for all users only if newer users go on to grow like older ones."
- Notebook reading: "The chained estimate is 25.1 at D180, not 30.7, and 20.3 at D120, not 31.9."
- Column label: "chained steps (users differ by step)".
- Summary risk row: "Newer users may be worth less | Giving newer users equal weight at early ages puts aurora D180 at 25.1, not 30.7".
- The formula note for *k*, "measured on the same users", is correct: one group is used from D7 to the last supported day.

| Segment | Horizon | Official | Chained | Official minus chained (90%) | Fixed cohort, T |
|---|---|---|---|---|---|
| aurora | D90 | 24.7 | 18.3 | 6.4 (2.6 to 10.7) | 23.3, D180 |
| aurora | D120 | 31.9 | 20.3 | 11.6 (3.2 to 21.7) | 26.8, D180 |
| aurora | D150 | 27.4 | 23.1 | 4.3 (-8.7 to 17.4) | 28.8, D180 |
| aurora | D180 | 30.7 | 25.1 | 5.6 (-9.3 to 20.6) | 30.7, D180 |
| borealis | D120 | -3.7 | 1.3 | -5.0 (-15.8 to 2.7) | -10.0, D150 |
| borealis | D150 | -3.7 | 7.6 | -11.3 (-45.3 to 12.1) | -3.7, D150 |
| cobalt | D90 | 11.8 | 10.0 | 1.9 (-1.3 to 4.8) | 13.3, D150 |
| cobalt | D150 | -37.8 | -35.4 | -2.4 (-14.8 to 8.7) | -37.8, D150 |
| dune | D120 | 31.4 | 28.3 | 3.1 (0.9 to 5.7) | 32.3, D210 |
| dune | D210 | 42.5 | 38.2 | 4.3 (-1.4 to 10.6) | 42.5, D210 |

**Settled rule.** Aurora D120: 38.4 official, 23.2 chained. Aurora D150 reverses: 18.3 against 25.2. Settled fixed cohorts stop at D150 for aurora, borealis; D120 for cobalt. Dune barely changes.

### Aurora D120 and D180

| Movement | Total | Same users | Eligibility (90%) |
|---|---|---|---|
| D60 to D120 | +16.4 | +8.3 | +8.1 (1.9 to 15.4) |
| D90 to D120 | +7.2 | +2.0 | +5.2 (0.2 to 11.4) |
| D120 to D150 | -4.5 | +2.8 | -7.3 (-26.4 to 5.8) |
| D150 to D180 | +3.3 | +2.0 | +1.3 (-15.3 to 15.0) |
| D120 to D180 | -1.2 | +3.9 | -5.1 (-28.2 to 14.2) |

- **The D120 peak is mostly who is counted.** 572 users aged 120-149 days average 50.3 at D120, or 16.2 without one user. The 615 who reached D180 average 26.8.
- **The dip after D120 is not users losing value.** The same users rose 3.9, though that interval runs from -10.5 to 16.2.
- **Newer aurora users look lower at equal age.** At D60, those under 120 days old average 18.2 less than the rest (4.5 to 33.1 less), or 9.2 less with the top user of each group left out. The 120-day split is one choice, made after seeing the data.
- **The settled rule gives the same peak,** larger: D120 to D150 is -20.1, of which +2.0 same users and -22.2 eligibility.

**Borealis and cobalt.** One user drives both. In cobalt D90 to D150, the same users account for all of the fall (-51.1 of -49.7). In borealis D90 to D150, the same users rose 10.1 and eligibility took away 10.8.

**Dune.** D90 to D210: +14.5, of which +11.2 same users and +3.3 eligibility. D180 to D210 adds 7.9, or 2.1 without user_07420.

### What each use allows

| Use | Curve | Caution |
|---|---|---|
| Describe past users who reached a horizon | Official | Movement between horizons mixes growth and eligibility |
| Average Market C user to date | Chained, as a sensitivity | Assumes equal later growth; noisy |
| Future acquisitions | Neither is tested | Aurora's official values may be too high |

Age, arrival date and calendar date are tied together here (calendar = arrival + age), and arrival dates aren't supplied. The split above separates *who is counted* from *change within them*. It does not show *why* groups differ.

## 2. Users past the last supported horizon

Diagnostics only. These users are also part of the D210 average, so this is not independent validation, and none of it is a supported observation.

### Dune, change since D210 for the same users

| To | Rule | Users (changed) | Own mean | Their D210 | Change (90%) | Largest gain, loss (VTD per user) | Without gain / without loss |
|---|---|---|---|---|---|---|---|
| D240 | official | 477 (37) | 36.2 | 38.2 | -2.0 (-7.2 to 1.0) | +0.3, -2.6 | -2.3 / 0.5 |
| D240 | settled | 323 (23) | 36.8 | 36.2 | 0.7 (-0.2 to 1.7) | +0.4, -0.2 | 0.2 / 0.8 |
| D270 | official | 217 (15) | 34.2 | 32.1 | 2.1 (0.8 to 3.8) | +0.7, none | 1.5 / 2.1 |
| D270 | settled | 214 (15) | 33.9 | 31.8 | 2.2 (0.8 to 3.8) | +0.7, none | 1.5 / 2.2 |
| D300 | official | 213 (19) | 34.3 | 31.9 | 2.5 (0.7 to 4.6) | +0.9, -0.1 | 1.5 / 2.6 |
| D300 | settled | 201 (18) | 36.7 | 34.0 | 2.7 (0.9 to 5.1) | +1.0, 0.0 | 1.8 / 2.8 |
| D330 | official | 183 (21) | 39.5 | 36.8 | 2.7 (0.3 to 5.5) | +1.1, -0.5 | 1.6 / 3.2 |
| D330 | settled | 134 (15) | 47.8 | 44.5 | 3.3 (0.6 to 6.8) | +1.5, -0.4 | 1.9 / 3.8 |
| D360 | official | 116 (13) | 71.9 | 67.4 | 4.5 (1.3 to 8.4) | +1.7, none | 2.8 / 4.5 |
| D360 | settled | 83 (10) | 99.7 | 95.5 | 4.2 (0.9 to 9.0) | +2.4, none | 1.8 / 4.2 |

**Growth each assumption implies since D210**

| To | Slowing (used) | Market A | Market B | Straight line | What the data say |
|---|---|---|---|---|---|
| D240 | 1.1 | 1.6 | 6.7 | 4.1 | Rejects B and line. No growth fits. Slowing and A sit just above the official interval because of one loss of 1,228; both fit under the settled rule |
| D270 | 2.1 | 1.6 | 9.5 | 8.2 | Rejects none, B and line. Slowing and A both fit |
| D300 | 2.9 | 1.6 | 12.8 | 12.3 | Same |
| D330 | 3.7 | 1.6 | 14.6 | 16.5 | Rejects B and line. No growth is excluded, but not once the largest gainer is left out (official rule) |
| D360 | 4.4 | 1.8 | 23.1 | 20.6 | As D270 under the official rule. Settled, a skew-adjusted interval reaches 26.9, so B and line can't be rejected |

"Rejects" means outside all four intervals tried: percentile, skew-adjusted, without the largest gain, without the largest loss. These describe the users seen. Between 10 and 21 users changed from D270 on, and one loss of about 350 to 550 would erase the growth. The D240 group had a loss of 1,228.

**The level matters more.** Official means at D240-D330 are 34 to 39; the planning values are 44 to 46. The users who reached D270 already averaged 32.1 at D210, against 42.5 for everyone there. Most of the gap is who is counted.

### Borealis and cobalt

| Cell | Users | Own mean | Same users at D150 | Change (90%) |
|---|---|---|---|---|
| borealis D180 | 496 | -26.4 | -31.1 | 4.7 (0.5 to 9.7) |
| borealis D210 | 373 | -33.1 | -43.5 | 10.5 (3.2 to 19.2) |
| borealis D240 | 69 | 210.3 | 155.2 | 55.0 (17.3 to 103.8) |
| cobalt D180 | 373 | 1.9 | 1.3 | 0.6 (-3.8 to 4.1) |
| cobalt D210 | 167 | 16.0 | 14.2 | 1.9 (-0.2 to 4.2) |
| cobalt D240 | 58 | -2.3 | -3.3 | 1.0 (-0.1 to 2.0) |

Borealis users grew, but D150 for the group ranges from -44 to +155 depending on who is left. Both segments stay as ranges or blanks. Ember, fjord, grove and harbor have no supported horizon to measure from.

### Aurora

The oldest user is at 200 days. **No data says anything directly about D210 or D240.** The last observed steps are the nearest evidence:

| Step, official rule | Users | Change (90%) | Slowing | Market A | Straight line | Market B |
|---|---|---|---|---|---|---|
| D120 to D150 | 1,444 | 2.8 (0.7 to 5.2) | 1.8 | 1.8 | 6.0 | 25.0 |
| D150 to D180 | 615 | 2.0 (-11.1 to 13.6) | 1.5 | 0.4 | 5.2 | 18.5 |

- D120 to D150 fits slowing growth and Market A, and rejects Market B and the straight line.
- D150 to D180 settles little: without one user the change is 8.0 (1.5 to 16.7). Only Market B falls outside.
- Only 106 users are settled at D180; their last step is 1.7 (-2.4 to 5.9).

## 3. Markets A and B

### Market A against log growth, in VTD

| View | Aurora log / A | Dune log / A |
|---|---|---|
| All 10 tests | 3.80 / 3.75 | 5.10 / 4.72 |
| A minus log (90%) | -0.04 (-1.7 to 1.2) | -0.39 (-1.3 to 2.4) |
| 30, 60, 90, 120 days back | 0.1/0.3, 0.2/0.6, 3.0/3.9, 5.4/4.8 | 7.8/7.9, 6.7/5.6, 4.5/3.8, 3.5/3.7 |
| Lead 30 | 0.8 / 1.9 | 4.1 / 4.3 |
| Lead 60 | 2.2 / 4.3 | 5.6 / 5.5 |
| Longest lead (one test) | 3.2 / 1.7 | 6.5 / 3.5 |
| Scored on older half / newer half of users | 2.7/1.8, 7.4/7.6 | 7.6/7.2, 2.9/2.4 |
| Without the user who matters most to the comparison | 4.1 / 3.6 | **1.4 / 2.9** |

- **The difference is noise.** The winner changes with origin and lead. Log tends to do better at short leads, A at the longest, where there is one test each.
- **Dune rests on user_07420.** Without them, log beats A by 1.6, and A (2.9) no longer beats no growth (2.5). Log still does (1.4). Without the three most influential users, no growth is best (1.0 against 1.6 and 4.3).
- **Aurora is steadier.** Log and A both beat no growth after every single removal, and after removing the three most influential.

### Does Market A carry its own information?

- **Combined with log, its best weight can't be pinned down:** 0.56 in aurora (-1.6 to 2.5), 0.93 in dune (-1.3 to 3.7).
- **The wrong segment works as well.** Errors when growth is borrowed from another Market A segment:

| Target | Own segment | Others |
|---|---|---|
| aurora | 3.75 | dune 2.65, borealis 3.14, ember 3.87 |
| dune | 4.72 | aurora 2.62, borealis 3.88, ember 3.98 |

Market B's ember curve does as well as Market A's aurora (3.60). So the tests reward any modest growth. They don't show that a segment's shape carries over. This is a placebo check, not a set of candidates.

### Smoothing

- Every supplied curve has had a running maximum applied, so it can never show decline. "Market A supports continued growth" is partly built in.
- Flat stretches hide falls, and later jumps catch up. Market B's aurora is 22.3 from D50 to D90, then 41.5. Its test errors are therefore no better than no growth up to D90 and 6 to 44 too high after.
- The supplied curves also change who is counted. Market A's aurora users fall from 6,622 (D180) to 2,057 (D210) and 648 (D240), just as its growth speeds up.

### The eligibility rule

- It asks only that a Market A cell exists, not that it agrees. Existence is not evidence about Market C.
- **Without the requirement,** one cell changes: aurora D270 would get 34.0. Dune is limited by its lead.
- **If Market A were unavailable,** the code would turn all six planning estimates into ranges, though no recommended value uses a Market A number. Borealis D240-D270 would become blank and some ember ranges would narrow.
- Market A does set the top of aurora's ranges (36.2 and 43.0 before sampling error) and of dune D240.
- **Recommendation:** keep aurora stopping at D240, stated as a cautious business limit: no market supplies an observed value after it. Don't present it as validation.
- **Code note:** `recommend.py` stops with a `KeyError` if fjord's Market B curve is removed, since fjord has no "unavailable" text. It doesn't affect the supplied data.

### If Market C followed Market B

| Cell | Planning | Market B path | Understated by | In range? |
|---|---|---|---|---|
| aurora D210 | 32.0 | 57.4 | 25.5 | **No** (17 to 50) |
| aurora D240 | 33.1 | no supported cell (36 users) | - | - |
| dune D240 | 43.6 | 49.2 | 5.6 | Yes |
| dune D270 | 44.6 | 52.0 | 7.4 | Yes |
| dune D300 | 45.5 | 55.3 | 9.9 | Yes |
| dune D330 | 46.2 | 57.1 | 10.9 | Yes |

The risk is too little spending, not loss. The opposite risk, a lower level, is nearer to the evidence: aurora's chained D180 is 25.1, and dune without one user is 31.7.

## 4. Do the ranges contain what they claim?

| Range | Contains | Leaves out |
|---|---|---|
| Planning, aurora and dune | Starting interval, no growth, slowing, straight line, Market A | Any decline after support; Market B by name |
| Dune planning | Market B, only because the starting interval is wide | The cell's own interval: D270 is -14.6 to 103.0, the range is 20.1 to 71.4 |
| Scenario | Every case and the cell's own interval | Aurora D270 has no Market B case, since no supported cell exists |

- Planning and scenario ranges follow different rules: only scenario ranges include the cell's own interval. Dune D360's range (5 to 191) is far wider than D330's (20 to 73) for that reason, not because one more month is so much riskier.
- **Excluding Market B from aurora's main range is justified.** It predicted 25.0 for D120 to D150; the same users gained 2.8. But D180 to D210 is unobserved, so it can't be ruled out.
- **Show it on its own line:**

> Aurora D210: plan on 32.0. Sensitivity range 17 to 50. Stress case, if growth follows Market B: 57, or 44 to 71 with the starting level's own uncertainty. Market B overshot aurora's past growth after D90, so this is not part of the range, and we can't give it a probability.
> Aurora D240: no Market B stress value; only 36 users support it there.

## 5. Evidence by segment

| Segment | Established | Assumed | Open |
|---|---|---|---|
| aurora | Grew 2.8 from D120 to D150 (0.7 to 5.2). Newer users lower at equal age | Growth keeps slowing after D180 | Everything after D200 |
| borealis | Same users grew after D150 | - | Sign of the level |
| cobalt | The D90 to D150 fall is within the same users, and one user drives it | - | Level; growth after D150 |
| dune | Slow growth after D210 among 116-217 users | They resemble the rest | Level: 42.5, or 31.7 without one user |
| ember, fjord | Under 500 users everywhere | - | Whether A or B applies |
| grove, harbor | 71 and 19 users | - | Everything |

## 6. The six planning estimates

| Estimate | Evidence | Verdict |
|---|---|---|
| aurora D210, 32.0 | Log beat no growth whichever user is removed; last clear step fits; nobody has reached it | Keep as conditional, with the Market B stress line |
| aurora D240, 33.1 | Same, 60 days out | Keep, weaker |
| dune D240, 43.6 | 477 users: -2.0 official, +0.7 settled. No growth fits too | Keep as conditional; say growth isn't shown here |
| dune D270, 44.6 | 217 users, +2.1 (0.8 to 3.8) against 2.1 implied | Growth fits best here. The level is the risk |
| dune D300, 45.5 | 213 users, +2.5 against 2.9 | Same |
| dune D330, 46.2 | 183 users, +2.7 (0.3 to 5.5) against 3.7 | Same, weaker |

All four dune values need a note: 34.6 instead of 46.2 at D330 without one user. The growth adds only 1 to 4 VTD, so holding 42.5 would lead to nearly the same decision.

## 7. Charts worth adding

1. **Aurora:** official, chained and fixed D180 cohort on one axis. Shows that the D120 peak is who is counted.
2. **Dune:** change since D210 with intervals, against the four assumptions. Shows what the six estimates rest on.

Nothing else here would change a decision.

## Limits

- Everything reuses the same Market C users, seen many times. Dune's D270, D300, D330 and D360 groups overlap, so they are one piece of evidence, not four.
- The backtest has 10 overlapping tests per segment. "No difference" between Market A and log means undetected.
- Intervals can't include a loss or gain nobody has had yet.
- Group differences can't be split into age, arrival or calendar effects.
- Whether older users represent future ones can't be tested with this data.
