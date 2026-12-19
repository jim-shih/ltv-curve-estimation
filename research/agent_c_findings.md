# Agent C: do extremes, cohorts, uncertainty or weak validation change the recommendation?

Code: `uv run python research/agent_c.py` (seeded, about 2 seconds). Table: `results/x3_lag_effect.csv`. Everything here is post hoc. Only X3 is an experiment; the rest is arithmetic on existing data and results. No user is left out of any estimate; "without" figures are sensitivities.

*Official* means `days_observed >= n`. *Settled* means `days_observed >= n + 13`. SE is the standard error of the official mean.

## Short answer

1. **Use official means as the headline in all 43 cells with 500 or more users.** Aurora D180 and cobalt D150 become observed cells. Show settled means beside them.
2. **The 13-day lag matters a little up to D30 and hardly at all later.** Who is counted matters far more.
3. **Observed is not the same as usable.** Borealis D60-D150 and cobalt D120-D150 are correct calculations but poor planning values, because one or two users set the sign.
4. **No validated extrapolation** stands. It should not by itself blank a cell that has a labelled conditional value.

## X3: what the lag does to official means

**Rule registered in advance:** falsified if missing growth exceeds a quarter of the SE. "Missing growth" is the unsettled share × 13 days (7 at D7) × settled users' daily growth over the interval ending at the horizon.

| Version of the bound | Cells over the limit, of 43 | Which |
|---|---|---|
| Registered point estimate | **9** | aurora D7, D20, D30; borealis D7, D14, D20, D30; cobalt D7, D14 |
| Upper bound (largest absolute end of the 95% bootstrap interval) | **14** | The 9 above, plus aurora D14, D50, D180; borealis D60; cobalt D20 |
| Check: each user's actual days short, along the settled curve | 3 | aurora D20; borealis D7, D14 |

**Verdict: falsified as a blanket claim.** "The lag is negligible" fails at D7-D30 in aurora, borealis and cobalt. From D40 on, no point estimate breaks the rule, and 24 of 27 cells pass even at the upper bound. Dune passes everywhere.

**Size.** The largest point estimate is 0.80 VTD at D7-D30 and 1.54 at any horizon (borealis D150). Settled and official means differ by at most 0.83 at D7-D30. The rule breaks there mainly because the SE is small, not because the bias is large. Aurora D20 is the worst case: 0.77 on a mean of 3.89, or 0.39 using actual days short.

| Cell | Official | Settled | Missing growth | Upper bound | Upper ÷ SE | Gap from who is counted |
|---|---|---|---|---|---|---|
| aurora D180 | 30.71 (615) | 33.14 (106) | 0.60 | 2.35 | **0.28, over** | +2.1 |
| cobalt D150 | -37.85 (643) | 6.56 (491) | 0.29 | 1.13 | 0.02 | +44.3 |
| borealis D150 | -3.73 (1,080) | -28.75 (542) | 1.54 | 4.73 | 0.17 | -25.8 |

- Aurora D180 is over the limit only at the upper bound with all 13 days missing. With actual days short (7.0 on average) it is 0.15.
- Cobalt D150 passes easily partly because its SE is huge (47). Using the SE without its top user, the ratio is still only 0.08.
- A wide SE makes the rule easy to pass. Without each cell's top user, borealis D60 would reach 1.10 and aurora D50 0.64 at the upper bound.

### Who drives the two disputed cells

**Cobalt D150: one person.**
- user_06403 was observed for 160 days, so is **3 days short** of settled. Recorded value goes from -9,392 at D120 to -29,014 at D150, which covers 27 of the 30 days.
- They create 45.1 of the 44.4 gap; everyone else nets to slightly below zero. Without them the official mean is 7.29, close to the settled 6.56.
- Leaving them out isn't justified. Three unseen days can't undo the loss unless they won back about 24,300, the amount needed just to bring the cell's mean to zero.
- The settled view is also inconsistent: this user *is* in settled D120 (at -9,392) and disappears at D150. Carrying the settled D120 value of -6.8 forward ignores a further loss of 19,622 that is already on record.

**Aurora D180: nobody in particular.**
- The 2.4 gap is well inside the settled SE of 15.9. The largest contributors offset each other: user_04177 (+8.7, settled), user_07807 (+6.1, settled), user_06050 (-5.2, settled), user_05230 (+4.8, settled).
- The largest values among unsettled users are user_09107 (2,962; 3 days short), user_11961 (2,225; 13 short), user_07734 (1,586; 8 short) and user_02816 (-1,489; 10 short).
- The settled rule discards 509 of 615 users to avoid a bias of about 0.3 to 0.6 VTD, and nearly doubles the SE, from 8.3 to 15.9.

### Which headline

- **D40 and later: official.** It uses more users, and the lag bias is small beside the noise.
- **D7-D30: official too, with a note** that aurora, borealis and cobalt may be understated by up to about 0.8 VTD. Settled is the cleaner figure there, but switching moves no value by more than 0.83, so a second headline rule isn't worth it.
- Even adding the worst-case bias, official has a smaller total error than settled in 31 of 43 cells. Cobalt D150 and aurora D150 are among the 12 exceptions only because the settled group happens to miss the largest user. A group that missed the rare event looks precise; it isn't.

**Strongest counter-argument.** Official means knowingly include incomplete outcomes. The bound also assumes unsettled users grow like older settled ones. If the data owner confirms two different extract dates, settled becomes the correct maturity rule, and aurora D180 and cobalt D150 lose support.

## Can each official curve be recommended as it stands?

| Segment | As a record of what happened | As a planning value |
|---|---|---|
| aurora | Yes, D7-D180 | Yes, with a wide range. user_09107 moves D150 from 27.4 to 19.5 and D180 from 30.7 to 25.9. The sign is safe |
| borealis | Yes, D7-D150 | **D7-D50 only.** Leave the planning value blank from D60 |
| cobalt | Yes, D7-D150 | **D7-D90 only.** Leave it blank from D120 |
| dune | Yes, D7-D210 | Yes. The steadiest segment to D180. At D210 user_07420 (7,011) adds about 11 of the 42.5 |

**Borealis from D60.** user_04812 lost about 28,000 between D50 and D60.

| Horizon | Official mean | Without user_04812 | Also without user_02377 |
|---|---|---|---|
| D60 | -3.1 | 6.0 | 4.1 |
| D90 | -3.0 | 8.1 | 5.8 |
| D120 | -3.7 | 10.6 | 7.2 |
| D150 | -3.7 | 22.4 | 13.2 |

**Cobalt from D120.** Two users matter.

| Horizon | Official mean | Without user_06403 | Also without user_12686 |
|---|---|---|---|
| D90 | 11.8 | 15.2 | 15.1 |
| D120 | -6.0 | 4.8 | 15.5 |
| D150 | -37.8 | 7.3 | 19.7 |

How to use these cells: show the official mean, the figure without the top user and the interval. Don't plan on either number as a point. Don't carry the earlier positive value forward as if the loss hadn't happened.

**Are the losses a cost to budget for?** Two of 8,749 users seen for at least 60 days in the four segments lost over 20,000. Spread evenly, that is about 6.5 VTD per user. With only two events, the 95% range for the rate is roughly one-eighth to 3.6 times that, so about 1 to 24 VTD. This assumes all four segments share the risk, which can't be checked. It shows why dropping these users would bias the mean upwards, and why their effect can't be priced.

**Counter-argument.** A blank discards a legitimate observation of the stated estimand. That's why the official value stays in the table and only the planning column is blank.

## Paired increments and early-trajectory starts

**Are they mean-preserving?** Only if newer and older users share the same expected later growth. Then each step's average change is unbiased for all users, and the steps add to the mean. Otherwise the sum mixes everyone's early value with older users' later growth and describes no actual group. Conditioning on early trajectory needs less: the same later growth *given* early behaviour.

| Last official horizon | Official mean (SE) | Paired sum (SE) |
|---|---|---|
| aurora D180 | 30.7 (8.0) | 25.1 (9.4) |
| borealis D150 | -3.7 (27.1) | 7.6 (10.6) |
| cobalt D150 | -37.8 (46.3) | -35.4 (41.8) |
| dune D210 | 42.5 (14.1) | 38.2 (11.7) |

- **It doesn't reliably reduce variance.** It is worse in aurora. Borealis improves mainly because user_04812's loss is averaged over 3,025 users at D60 rather than 1,080 at D150.
- **The assumption is doubtful.** Older and newer users differ in activity: aurora 23.6% vs 15.8%, borealis 20.7% vs 13.4%, dune 10.6% vs 22.9%. Cobalt shows no difference.
- **E4 didn't show a gain.** Loss was 45.7 vs 69.5, but the interval for the difference runs from -52 to +54, and the gain is all in aurora.
- **No decision changes.** Borealis's sign flips, but both versions are within noise of zero. Cobalt D150 stays strongly negative.

**Recommendation:** keep it as a check, not a headline. **Counter-argument:** it has lower loss than the mature mean in E4, and the official mean also depends on cohorts being similar when applied to new users.

## The production framework's three constraints

Applied to official means, in VTD at D360 unless stated:

| Segment (last official horizon) | Observed mean there | Running maximum: lift there | Line on raw means | Line after running maximum | Production minus last observed |
|---|---|---|---|---|---|
| aurora D180 | 30.7 | 1.2 | 69.9 | 74.4 | +43.7 |
| borealis D150 | -3.7 | 8.2 | -17.8 | 7.1 | +10.8 |
| cobalt D150 | -37.8 | **51.9** | -70.7 | 26.4 | +64.3 |
| dune D210 | 42.5 | 0.0 | 58.2 | 58.1 | +15.5 |

- **Running maximum: depart in every segment.** Net value can fall. The rule replaces cobalt's -37.8 with +14.1 and borealis's -3.7 with +4.5. It matters little in aurora (at most 4.5, at D150) and dune (0.4), so dropping it costs nothing there.
- **Straight line: depart as a recommendation, keep as the upper scenario.** In the existing backtest it overshoots by 9.6 in aurora and 20.0 in cobalt, though that evidence is moderate. In borealis and cobalt the slope's sign depends on whether the running maximum is applied.
- **Floor at zero: depart, though today it changes nothing.** It never binds after the running maximum. Without the running maximum it would bind at all 7 later horizons in both borealis and cobalt, and hide losses of up to 17.8 and 70.7.

**Counter-argument.** The smoothing protects a curve from noise, and borealis and cobalt are mostly noise. But it protects in one direction only, so it biases the mean upwards.

## Are the project's own rules too strict or too loose?

| Rule | Judgement | Why |
|---|---|---|
| Settled count of 500 for an observed cell | **Too strict** | Demotes two cells that meet the assignment's rule, to avoid a bias of under 1 VTD (2.4 at the upper bound) |
| Tested-lead cap | **Too loose in borealis and cobalt** | "Tested" is not "passed". Flat misses by 37 at borealis's longest lead and by 23-25 at cobalt's 60-70 days. Both start from a base whose sign one user decides |
| Tested-lead cap | About right in aurora and dune | Flat misses by up to 13 in aurora and 12 in dune. Each longest lead is a single backtest cell |
| Fragility: one user over 25% of variance | **Too loose a trigger to be useful** | Flags 32 of 43 official cells, including some steady ones. "One user flips the sign" flags 6, exactly borealis D60-D150 and cobalt D120-D150. Use that for planning; keep the other as a diagnostic |
| "No validated extrapolation" | Right as a label, too strict as a reason to blank | Flat still ranks first in a third of simulated markets with moderate true growth, so failing the test doesn't show growth is zero |

**Useful evidence not yet used: the same users after the base.** For users observed at both horizons (official rule, descriptive, small and older groups):

| Segment | From base to | Users | Change | 90% interval |
|---|---|---|---|---|
| dune D210 | D240 | 477 | -2.0 | -7.2 to 1.0 |
| dune D210 | D270 | 217 | +2.1 | 0.8 to 3.8 |
| dune D210 | D300 | 213 | +2.5 | 0.7 to 4.7 |
| dune D210 | D330 | 183 | +2.7 | 0.4 to 5.5 |
| dune D210 | D360 | 116 | +4.5 | 1.2 to 8.5 |
| borealis D150 | D180 | 496 | +4.7 | 0.5 to 9.8 |
| cobalt D150 | D180 | 373 | +0.6 | -4.0 to 4.1 |

- **Dune:** this supports a conditional value near the D210 level with little further growth, through D330 or D360. It points to flat or slowing growth rather than production's +15.5 at D360. Don't use the raw D360 mean: 71.9 falls to 11.6 without user_07420.
- The D240 drop is also one person (user_03335, -1,228); without them the change is +0.5.
- **Borealis and cobalt:** small later changes don't rescue an unusable base, and user_06403 is not among cobalt's 373.
- Counter-argument: these users are the oldest, the intervals are too narrow for such heavy tails, and the assignment's threshold exists to stop reliance on groups this small. Use it to choose between scenarios, not as a support claim.

## Decisions

| Change | Keep |
|---|---|
| Official mean as headline; settled beside it | Raw mean as the estimand; nobody removed |
| Aurora D180 and cobalt D150 become observed; extrapolation starts there | No validated extrapolation |
| Separate "observed" from "planning value"; blank planning values in borealis from D60 and cobalt from D120 | Paired increments as a check only |
| No flat, slowing or linear planning scenarios for borealis and cobalt | Straight line as an upper scenario in aurora and dune |
| Dune later horizons: conditional, flat to slowing | Departure from monotonicity and the zero floor |
| Note on lag at D7-D30 | Blank where nothing supports a value |

## What the data supports

- No recorded value changes within 13 days of a horizon.
- From D40 the lag's average effect is small beside sampling noise, if unsettled users grow like settled ones.
- The cobalt D150 disagreement is one user, 3 days short.
- One user decides the sign in 6 of 43 official cells.
- The running maximum raises cobalt's last observed value by 51.9.

## What is assumed and can't be checked here

- Why values stop early, and whether A and B share the lag.
- That unsettled users grow like older settled users.
- What user_06403 did in the 3 missing days.
- Whether the extreme values are real play, errors or adjustments.
- How often losses near 28,000 occur, and whether segments share that risk.
- That past cohorts represent future ones.
- The error the business can accept, so "unusable" here means only that the sign is undetermined.
