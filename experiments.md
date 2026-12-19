# Experiment history

Each question and falsification criterion below was written before the experiment ran. Results are added afterwards and never edited out.

| ID | Question and motivating evidence | Competing hypotheses | Test | Falsified if |
|---|---|---|---|---|
| E1 | Does growth slow in Market C? Activity fades and dune slows | Straight line; no growth; tail noise only | Pseudo-snapshots at 30-120 days back, frozen adoption rules | The candidate fails any adoption rule |
| E2 | Which shape holds out to D360? Only A/B reach it | Shape is market-specific, or smoothing favours straight lines | Cut A/B curves at D90, D120 and D150 and predict supported later cells | One shape does not win in at least 6 of the 8 curves that reach D360 |
| E3 | Is value per change constant as activity fades? The activity model needs it | Survivors are worth more; the tails hide any trend | Same users: mean change per active user, D90-150 vs D30-90. Also growth among users with and without early activity | The interval for the difference excludes zero |
| E4 | Do cohort-aware estimators predict newer users better? Older aurora and borealis users were more active | Cohort differences do not reach the raw mean | Predict the mean of users who settled after the cutoff, who share no users with the estimate: mature mean, paired increments, reweighting by early activity | No lower loss than the mature mean, or the interval includes zero |
| E5 | How far can tails move a recommendation? | Extremes wash out with more users | Remove each influential user; add one gain or loss as large as the largest seen | Any single user changes a class or the sign of growth |
| E6 | Can market steepness be separated from segment shape? Removing it cut A-to-B error to 1.21, in sample | Chance among four pairs | Estimate steepness from three segments and predict the fourth | It does not beat direct transfer in both directions and in at least 3 of 4 segments |
| E7 | Do conclusions depend on the 13-day rule? Its cause is unconfirmed | The lag is irrelevant | Rerun E1 with lags of 0, 10, 13, 16 and 20 days | The adoption decision changes |
| E8 | Are the intervals honest? | Heavy tails break them | Synthetic coverage, plus coverage across pseudo-snapshots | 80% intervals cover less than 70% |

Independent validation and a red-team review follow E8.

## Iteration 0: the validation framework

- **Evidence.** Exploration showed four segments and heavy tails make most comparisons weak.
- **Change.** Built the harness and tested it on synthetic markets with known answers.
- **Result.** The draft rules rejected the true model 88-100% of the time in most scenarios. Two criteria were miscalibrated and were loosened using synthetic data only.
- **Decision.** Rules frozen and committed before any candidate was run on Market C.
