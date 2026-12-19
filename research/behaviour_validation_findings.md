# Independent check of the behavioural findings

All checks reuse Market C data that was already inspected. They test reported findings and do not validate a forecast. Code: `research/behaviour_validation.py` (own code, seeded, about 10 seconds). Tables: `results/validation_*.csv`.

**Result.** No recommendation changes. Claims 1, 2, 3 and 5 stand with changed wording. Claim 4 stands.

## Verdicts

| Claim | Verdict | What to say instead |
|---|---|---|
| 1. D30 features predict how often and how much value moves | Stands, reworded | They predict how often, and the *rank or log size*. They barely predict VTD amounts |
| 2. They don't predict the mean or its direction | Stands, reworded | The mean is *undetermined*, not shown to be unrelated. Direction is weakly predicted: frequent changers gain less often |
| 3. No method merits integration | Stands, reworded | True for changing recommendations. Paired steps belong in the table as a sensitivity |
| 4. No further experiment | Stands | |
| 5. Momentum explains most of the spread in frequency | Second half fails as worded | One-step momentum can produce most of the spread but not the long memory. Fixed user levels can't explain the pattern alone either |

## Claim 1: movement

- **Recomputed from the raw file.** All 120 correlations I compared match Agent A's to four decimals. Changes: 0.51 (0.47 to 0.56) with later change count, 0.46 (0.41 to 0.50) with later movement. Early movement: 0.41 and 0.42.
- **No leak.** With every value after the cutoff replaced by noise, all features are unchanged (27 of 27 feature and window pairs). Skipping D30-D40, so that feature and outcome share no value, leaves 0.47 and 0.42.
- **Consistent.** Both features are positive for both outcomes in all eight segment-by-age groups, from 0.21 to 0.61.
- **Not a few users.** Without the 100 largest movers: 0.51 and 0.46.
- **Out of sample.** Trained on older users, scored on newer ones. Skill is the cut in squared error against a constant.

| Outcome, D30-D120 | D7-D30 split | Fifths of D30 VTD | Fifths of absolute D30 VTD | Change count | Movement groups |
|---|---|---|---|---|---|
| Log movement | 27% | 14% | 19% | 43% | 44% |
| Movement in VTD | 0.5% | 0.8% | 1.2% | -0.6% | 2.6% (-0.2 to 6.1) |
| Net change in VTD | -0.3% | -0.9% | -0.2% | -6.6% | -1.2% |

- On log movement, change count beats the split by 16 points (13 to 20). It gives 43% with each segment left out in turn, and 38% when training stops before the scored window (D30-D60).
- At D60 the movement rule scores 55% on the log scale and -13% in VTD.

## Claim 2: mean and direction

- **Out of sample, no rule reliably beats a constant for net change.** The best pooled result in any design is 1.1% (-6.9 to 5.5).
- **Gap: highest third by early movement minus other early changers, D30-D120.** Pooled +81 (-10 to 179).

| Segment | Gap (95%) | Older / newer users | Without 10 largest movers |
|---|---|---|---|
| aurora | +182 (65 to 354) | +72 / +295 | 45 |
| borealis | +109 (-9 to 293) | +185 / +50 | 33 |
| cobalt | -171 (-519 to 61) | -78 / -260 | 16 |
| dune | +77 (21 to 153) | +40 / +87 | 3 |

- **Aurora is the exception to "no relation".** Its gap is positive in both age halves and at D60 (+36, 6 to 70). The intervals are too narrow: centred resamples reject 17% of the time instead of 5%. Without its ten largest movers the gap among newer users is 15.
- **From D60** the pooled gap excludes zero: +64 (27 to 111). It falls to 15 without the ten largest movers, so it rests on few users.
- **Direction.** Users with two or more early changes gain less often than users with none, among those who move: aurora -7 points (-15 to 2), borealis -19 (-28 to -9), cobalt -29 (-39 to -17), dune -11 (-24 to 1). Pooled shares are 88% to 70% in older users and 85% to 70% in newer ones. Agent A's own table has this passing Holm.
- A higher chance of loss alongside larger gains is why the mean stays open.

## Power

Real users resampled within group, with a known gap added. Smallest gain found 80% of the time, in VTD:

| Contrast, D30-D120 | Pooled | aurora | borealis | cobalt | dune |
|---|---|---|---|---|---|
| Highest third minus other changers | 126 | 160 | 164 | 483 | 78 |
| Any early change minus none | 65 | 54 | 172 | 161 | 27 |

- For losses the pooled figures are 138 and 49.
- Pooled figures are reliable (128 and 82 after correcting the false positive rate). Segment figures are **optimistic**: correcting aurora's 160 gives 361.
- Power at the observed pooled gap of 81 is 48%. **Claim 2 could simply be a lack of power.** Mean growth is 23 in aurora and 2 pooled, so useful gaps would often be missed.

## Claim 3: which mean each method targets

With own shares, Σ(n_k/n)·mean_k = Σy/n, so the result is the plain mean. For the rest, let f be the share of users not yet mature.

| Method | Target | Correct for all acquired users if |
|---|---|---|
| Mature mean, own-share strata | Mature users: the assignment's definition | Newer users have the same mean |
| Paired (b = 1), chain of steps | All users | Newer users have the same *growth* |
| Fitted slope | All users | Same Y - bX, with b set by a few users |
| Post-stratified | All users | Same mean within each group |
| Tail borrowing | Neither, unless tails are equal across segments | Same tail rates and sizes in every segment |

Numerically, with aurora users resampled (error against all users; simulation error about 0.4):

| Newer users differ by | Mature mean | Paired | Post-stratified |
|---|---|---|---|
| Nothing | 0.3 | 0.1 | 0.3 |
| Level +10 | -7.3 | -0.5 | -7.3 |
| Growth -10 | 6.5 | 6.6 | 6.5 |
| Fewer early changers | 6.2 | 4.5 | -0.2 |
| Fewer, and they grow 30 less | 12.6 | 10.6 | 6.0 |

So every method except own-share strata answers a different question once cohorts differ. I checked tail borrowing by algebra only.

**Variance against the official mean**

| Cell | Method | Bootstrap | Formula |
|---|---|---|---|
| aurora D150 | paired from D30 | 0.51 | 0.53 |
| borealis D150 | paired from D30 | 0.96 | 0.96 |
| borealis D150 | paired from D60 | **0.18** | 0.39 |
| cobalt D120 | paired from D30 | **1.07, worse** | 1.08 |
| aurora D180 | chain from D7 | **1.33, worse** | none |

**The borealis gain is overstated.** Agent B's "61-85%" mixes the two columns: 61% is the formula for pairing from D60, 85% the bootstrap for the chain. The formula assumes newer users vary as much as mature ones. Their D60 standard deviations are 84 and 875, because the one 27,657 loss is among the mature users. The bootstrap therefore treats newer users as unable to have such a loss.

## Claim 5: frequency

Correlation between "changed" in two intervals, settled D7-D120 users:

| | Observed, 1 / 7 steps apart | One-step momentum | Fixed user levels |
|---|---|---|---|
| aurora | 0.68 / 0.33 | 0.68 / 0.06 | 0.56 / 0.52 |
| borealis | 0.72 / 0.42 | 0.72 / 0.09 | 0.63 / 0.57 |
| cobalt | 0.72 / 0.52 | 0.72 / 0.10 | 0.64 / 0.60 |
| dune | 0.61 / 0.32 | 0.61 / 0.03 | 0.50 / 0.50 |

- The spread beyond chance is confirmed: aurora's variance is 5.9 against 1.2. Momentum gives 4.4, or 69% of the excess.
- That share isn't an explanation. The momentum rates are fitted to the same data, so they absorb lasting differences between users. Beyond one step, momentum forgets far too fast in all four segments.
- Fixed levels (a normal spread on the log-odds scale, matched to the variance) forget too slowly. Slowly drifting activity, or both effects together, would fit better. I did not fit either.

## Feasibility

| Factor | Classification | Agents |
|---|---|---|
| Early movement size | Explanatory only | Agree. Aurora's mean gap should be reported as open |
| Change count | Explanatory only | Agree |
| Recency | Explanatory only; nearly the same as count | Agree |
| Concentration | Unsupported by the data (-0.02 with movement) | Agree |
| Sign reversals | Unsupported (0.13 with movement, 0.00 with net) | Agree |
| Growth slowing, per user | Unsupported (-0.14 with movement, 0.00 with net). Segment-level slowing stays a scenario | Agree |
| Tail decomposition | Sensitivity. Borrowing tails across segments: unsupported | Agree |
| Paired steps | Sensitivity | **Differ:** should be shown beside the official mean, not only set aside |
| Control variate, fitted slope | Unsupported: one user sets it | Agree |
| Mix adjustment | Sensitivity for means, explanatory for activity | Agree |

Nothing is suitable for model integration or estimator improvement.

## Aurora: should the recommendation change?

**No. State it as a risk and show the number.**

| Horizon | Official | Paired steps | Difference (95%) |
|---|---|---|---|
| D60 | 15.5 | 13.3 | -2.2 (-4.5 to -0.3) |
| D90 | 24.7 | 18.3 | -6.4 (-11.6 to -2.2) |
| D120 | 31.9 | 20.3 | -11.6 (-23.9 to -2.3) |
| D150 | 27.4 | 23.1 | -4.3 (-20.6 to 12.0) |
| D180 | 30.7 | 25.1 | -5.6 (-21.9 to 12.8) |

- The official mean is the quantity the assignment defines. Paired steps describe all acquired users, and only if growth is equal across cohorts.
- That condition is doubtful. Early changers among newer users were active less often from D30 to D60 (-11 points, -17 to -5). Yet from D30 to D120 the newer half of mature users grew by 36 VTD against 10 for the older half. The bias has no settled direction.
- **The D60-D120 gap is clear**, so this isn't only noise. At D180, where the planning estimates start, it is not.
- Starting from 25.1 would move D210 from 32.0 to about 26.4 and D240 from 33.1 to about 27.5. Both lie inside the stated ranges (17 to 50, 17 to 57).

## `recommend.py`

I rebuilt all 136 statuses and every recommended value from the rules: all match. The 47 project tests pass. No planning estimate is called validated.

- **dune D360** is treated consistently: 150 days exceeds the tested 120, so it gets a range and no value.
- **ember D7-D60** is consistent: all seven are "Observed, low support", each with at least 96% of users mature, a sampling interval and no recommended value.

**Problems**
1. **Scenario ranges leave out sampling error** (lines 83 and 90-96). In 13 of the 14 scenario cells with 100 or more own users, the range is narrower than the plain 90% interval of the cell's mean. Fjord D50 is 12.1 to 12.4, against -0.6 to 26.6. Fjord D30 is 11.0 to 12.1.
2. **Dune's range narrows past the tested lead.** D330 is 20 to 73, D360 is 43 to 66. Its own 116 users average 71.9, outside that range. Aurora narrows the same way from D240 (17 to 57) to D270 (31 to 45).
3. **The documents are out of date.** `PROTOCOL.md` section 11 and the decision matrix in `note.md` still list five statuses, give dune D360 a conditional value of 47.0 and call ember D7-D60 conditional. The amendment log has no entry for the change.
4. **The table doesn't say that slowing growth failed the frozen rules.** Only the script's first line calls planning estimates conditional. The `method` or `reason` text should say so.

## Errors in the reports

| Where | Problem |
|---|---|
| `behaviour_findings.md`, "Direction and the mean" | "116 of 138 large gains" should be 115, as in its own `behaviour_groups.csv` |
| `behaviour_findings.md`, "Answer" | "How much a user's value will move" holds for ranks, not VTD amounts |
| `behaviour_findings.md`, B2 | Comparing variances alone makes momentum look sufficient for most of the spread |
| `behaviour_estimators_findings.md`, "Why no experiment is proposed" | "61-85%" mixes a formula and a bootstrap |

**Definitions using later data.** "Large" (100 VTD) was set after looking at later movement; claims 1 and 2 don't use it. "Size if moved" and "gain if moved" select on a later outcome, so they describe and can't be used as forecasts. Thirds use early data only. The maturity filter uses age only.

## Is another experiment warranted?

No. Pairing and reweighting were already tested in E4. From D30, pooled gaps under about 126 VTD can't be found reliably, and no feature result could change a cell. More mature users would help; another look at these wouldn't.

## Not checked

- Agent A's B3 and B4 tests, the reweighted B5 figures, and Agent B's R² and tail-rate tests.
- Whether the source revised early values later. One snapshot can't show it.
- Performance on users outside this file.
