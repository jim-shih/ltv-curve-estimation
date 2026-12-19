# Can behavioural features improve the mean or the forecast?

Feasibility only. No new estimator was scored on held-out outcomes. All of it is post hoc, on data already inspected.

Run `uv run python research/behaviour_estimators.py` (seeded, about 10 seconds). Tables: `results/estimator_*.csv`.

## Answer

1. **Nothing here should change a recommendation.** No new experiment is proposed.
2. **Behavioural features predict whether value changes later, and how large the change is.** They don't reliably predict its mean, which is what the estimand needs.
3. **The only large variance cuts come from early value itself** (paired increments). E4 already tested that and didn't adopt it.
4. **The six sign-fragile cells can't be rescued by adjustment.** They need a variance cut of 78-99%.

## Setup

- X is a user's value at an early cutoff, known for N users. Y is the value at h, known for the n of them who are mature. f = 1 - n/N is the share not yet mature at h.
- *Official* is `days_observed >= h`. *Settled* adds 13 days, to both X and Y. Figures are official unless stated.
- "Variance ratio" compares with the mature mean. Below 1 is better.
- The official mean is already exact for the mature users. Adjusting only helps if the target is all acquired users.

## 1. Stratification and post-stratification

**Own shares: nothing changes.** Sum of (n_k/n) × mean_k = total/n, the plain mean. The bootstrap variance ratio is 1.00 in all cells.

**Shares W_k from all N users, w_k among mature users:**

Var ≈ (1/n) Σ W_k² σ_k² / w_k + (1/N) Σ W_k (μ_k - μ)²

- If W = w, the ratio is 1 - f·η², where η² is the between-group share of variance. For the known D7-D30 split, η² is at most 1.2%, so the gain is at most 0.7%.
- The bootstrap shows far more. The exact formula reproduces it, and the reason is that W ≠ w:

| Segment | Changed D7-D30: all users vs mature at last horizon | Ratio if W = w | Actual ratio, D60 to last horizon |
|---|---|---|---|
| aurora | 29% vs 37% | 0.99-1.00 | 0.62-0.81 |
| borealis | 31% vs 36% | 1.00 | 0.72-0.82 |
| cobalt | 38% vs 37% | 1.00 | 0.95-1.05 |
| dune | 31% vs 27% | 1.00 | 1.00-1.08 |

- The changed group holds about 99% of the variance in aurora and borealis. Newer users contain fewer of them, so the noisy group gets less weight. That is a different population mix, not extra information. In dune the mix moves the other way and variance rises.

**Needs:** E[Y | group] equal for older and newer users. **Support:** doubtful, see section 6.

## 2. Control variates and paired increments

Estimator: Ȳ_n + b(X̄_N - X̄_n).

- Var/(σ_Y²/n) = 1 - f(2bσ_XY - b²σ_X²)/σ_Y². The best b = σ_XY/σ_X² gives **1 - f·ρ²**. A perfect predictor still leaves n/N.
- **Relation to E4:** b = 1 gives X̄_N + mean(Y - X), the one-step paired estimator. E4 predicts newer users only: X̄_new + mean(Y - X). Weighting the mature mean by n/N and E4's prediction by f gives b = 1 exactly. Pairing beats the mature mean only if σ_XY > σ_X²/2.
- **Bias:** -f × (newer minus older mean of Y - bX). Simulation with normal and t(3) data matches the variance formulas to within about 0.05; at ρ = 0.2, b = 1 raises variance by about half.

Correlation of D30 value with value at h:

| Segment | h | ρ (90% interval) | Without top user | Without top 5 | Ratio, best b | Ratio, b = 1 |
|---|---|---|---|---|---|---|
| aurora | D60 | 0.96 (0.93 to 0.99) | 0.94 | 0.90 | 0.74 | 0.78 |
| aurora | D120 | 0.95 (0.72 to 0.98) | 0.91 | 0.66 | 0.46 | 0.64 |
| aurora | D150 | 0.92 (0.66 to 0.98) | 0.71 | 0.70 | 0.39 | 0.53 |
| aurora | D180 | 0.33 (-0.14 to 0.74) | 0.15 | 0.66 | 0.90 | 0.91 |
| borealis | D60 | 0.24 (0.10 to 0.89) | 0.81 | 0.69 | 0.98 | 0.99 |
| borealis | D120 | 0.23 (0.06 to 0.85) | 0.72 | 0.52 | 0.97 | 0.98 |
| borealis | D150 | 0.30 (0.02 to 0.91) | 0.82 | 0.25 | 0.93 | 0.96 |
| cobalt | D60 | 0.81 (0.56 to 0.93) | 0.73 | 0.76 | 0.91 | 0.91 |
| cobalt | D120 | -0.28 (-0.72 to 0.68) | 0.28 | 0.45 | 0.97 | 1.08 |
| cobalt | D150 | -0.61 (-0.92 to 0.68) | 0.25 | 0.57 | 0.80 | 1.08 |
| dune | D120 | 0.90 (0.78 to 0.98) | 0.88 | 0.82 | 0.95 | 0.95 |
| dune | D210 | 0.82 (0.63 to 0.93) | 0.75 | 0.90 | 0.81 | 0.83 |

All 27 cells, both maturity rules and every cutoff are in `estimator_correlation.csv`.

- **Settled users differ where n is small or one user is excluded:** aurora D150 0.75, aurora D180 0.75 (106 users), cobalt D150 0.25 (its largest loser isn't settled).
- **Don't use a fitted slope.** In cobalt D150 it is -5.7, set by one user, and it moves the mean from -37.8 to -14.2. In aurora D120 the bootstrap ratio is 0.20 against 0.46 from the formula, because the same few users set both the slope and the mean.
- **A later cutoff helps borealis.** From D60, b = 1 gives 0.65 at D120 and 0.39 at D150. That cutoff was picked after seeing the data, and it works by averaging the one large loss over 3,025 users instead of 1,080.
- The chain of paired steps from D7 gives the lowest SE for borealis D150: 11.2 against 28.6. The mean becomes 7.6, with a 90% range of -12.4 to 23.4, so the sign is still open.

**Dune D210:** 42.5 (20.9 to 68.4) officially, 40.1 (21.0 to 63.0) with b = 1, 38.2 (20.4 to 60.0) with the chain. The range narrows by 12-17% and the recommendation stays.

## 3. Conditional expectation

Var(Y) = within groups + between groups.

- The between part is at most 1.2% for the known split and at most 8.7% for five groups using the split, the sign and the size of D30 value.
- The within part carries the variance. In aurora and borealis 99% of all variance sits inside "changed early" (74% at aurora D180); in dune 32-52% does, so users quiet before D30 matter there.

**Needs:** the same as section 1. **Not worth adding.** It is the decomposition already reported in E3.

## 4. Chance of change × size

- p̂ × mean size = total change / n, the plain mean change. The estimate is unchanged.
- Var(change) = p·σ_size² + p(1 - p)·μ_size². Size carries 97-100% in every cell, occurrence 0-3%.
- So predicting *who* changes, which features do well, targets the part that carries almost no variance.

**Needs:** nothing as an identity; stable p and size to extrapolate. **Not worth adding.**

## 5. Body and tails

E[V] = body + p₊m₊ - p₋m₋. With k events, p has a relative error of about 1/√k: 100% for one event, 71% for two.

Distinct users ever beyond each size while mature, gains / losses:

| Segment | 1,000 | 5,000 | 10,000 |
|---|---|---|---|
| aurora | 14 / 6 | 2 / 0 | 2 / 0 |
| borealis | 9 / 11 | 1 / 2 | 1 / 1 |
| cobalt | 7 / 4 | 0 / 2 | 0 / 1 |
| dune | 6 / 3 | 1 / 0 | 0 / 0 |

- **p and m can't be estimated beyond 5,000.** A segment with no losses there isn't safe: aurora's 0 in 2,016 at D120 allows up to 1.8 per 1,000.
- **Borrowing** pools the tail term over segments. It keeps the four-segment total but moves losses between segments. It needs equal p *and* m in all segments.
- **Support:** one common rate of losses over 1,000 has p = 0.03 at D60 and 0.05 at D90 (14 tests run). Beyond 5,000, a tenfold rate difference in cobalt would be noticed only 30-44% of the time. Not rejecting means little.

Effect on the six cells, over boundaries of 1,000 to 10,000:

| Cell | Official (SE) | Borrowed mean | Borrowed SE | 90% range at 5,000 |
|---|---|---|---|---|
| borealis D60 | -3.1 (9.6) | 4.4 to 7.3 | 4.1-4.7 | -3.4 to 10.9 |
| borealis D90 | -3.0 (11.7) | 7.0 to 10.6 | 5.5-6.1 | -2.8 to 16.0 |
| borealis D120 | -3.7 (15.2) | 5.6 to 11.4 | 7.3-8.1 | -7.7 to 17.3 |
| borealis D150 | -3.7 (28.4) | 2.0 to 10.7 | 11.6-14.8 | -20.1 to 20.3 |
| cobalt D120 | -6.0 (16.3) | -5.4 to 13.9 | 7.7-17.3 | -0.8 to 28.0 |
| cobalt D150 | -37.8 (48.2) | -4.3 to 8.5 | 11.6-17.5 | -14.3 to 28.5 |

- Signs turn mostly positive because the loss is charged to other segments: aurora D150 falls from 27.4 to 8.4 at 5,000.
- Cobalt's sign depends on the boundary. Three of the 24 intervals exclude zero, only at boundaries of 1,000 or 2,000.
- **Don't integrate.** The result is the assumption, not the data.

## 6. Cohort mix

Newer users' expected growth differs by (share gap) × (growth gap between groups), if growth within each group is the same.

- **The mix effect is small:** -1.5 to -5.4 VTD in aurora, with intervals below zero. Elsewhere it is between -2.6 and +3.6 and every interval includes zero.
- **The weaker condition also looks wrong.** Among users who changed by D30, newer users were less often active from D30 to D60:

| Segment | Newer minus older, users settled at D60 but not D120 vs settled at D120 (95%) |
|---|---|
| aurora | -11 points (-17 to -5) |
| borealis | -10 points (-16 to -4) |
| cobalt | -14 points (-24 to -4) |
| dune | -13 to +16 points, undecided (D150 split) |

- Splitting at D90 or D150 instead gives the same direction in aurora, borealis and cobalt. Two of those six intervals include zero: aurora D90 and borealis D150.
- **In VTD the picture is undecided.** Aurora's newer changed users grew 28 less (5 to 61) at the D120 split, but 9 more (-13 to 39) at the D150 split. Every borealis, cobalt and dune interval includes zero.
- So reweighting by the early split removes part of the cohort difference, not all. E4 found the same: loss 40.9 vs 69.5, interval -99 to +68.

## What each method assumes

| Method | Condition for an unbiased all-user mean | Supported? |
|---|---|---|
| Mature mean | E[Y] equal across cohorts | Doubtful in aurora; undecided elsewhere |
| b = 1, chain | E[Y - X] equal. Different, not strictly weaker | Undecided. D30-D60 growth differs in aurora at one of three cohort splits |
| Fitted slope | E[Y - bX] equal | As above, plus slope set by one user |
| Post-stratified | E[Y given group] equal | Activity within group differs in three segments |
| Tail borrowing | Same tail rates and sizes across segments | Weak evidence against; little power |

## Do features add to early value and the known split?

Seven features at D30, D60 and D90: number of changed intervals, change in the last interval, largest change, concentration, sign reversals, total losses, pace change. Known terms are the value, its signed and absolute log, and any change so far. R² is in sample.

| Later outcome | Segment-window tests passing at p < 0.01, of 20 | Typical extra R² |
|---|---|---|
| Any change | 20 | 0.07-0.25 |
| Log size, if any change | 16 | 0.02-0.12 |
| Gain rather than loss | 4 | mostly under 0.06 |
| Change in VTD | **1** | about 0 to 0.10 outside dune |
| Change in VTD, without top user | **0** | |

- **An ordinary permutation test misleads here.** It marks 34 of 140 single-feature tests on VTD change at p < 0.01; a sign-flip test, which respects unequal spread, marks 8. The table uses sign flips.
- **Dune is the exception, and it is two people.** Extra R² is 0.42 for D30 to D120, but two users hold 79% of the variation.
- **Effect on the mean:** all seven features together would cut variance by at most 2.5 points beyond the known terms (5.6 with the top user left out), before paying for fitting them.

## Forecasts beyond support

- Log growth is linear in paired growth, so separate forecasts for each group, with own shares, add up to the pooled forecast exactly.
- The starting level carries the uncertainty. Aurora D240 has SE 9.0, of which the level alone is 8.3. Dune D360 has 15.9, level alone 14.5. Perfect knowledge of growth under this shape would cut the SE by 8-9%.
- Aurora has no user past D180, so no feature can teach growth there. This covers sampling error only, not whether the growth shape is right.

## Why no experiment is proposed

- **The big gains are already tested.** Pairing and reweighting by the early split were E4.
- **New features offer too little.** A 5% variance cut needs about 613 independent backtest cells for 80% power, with normal errors and noise-free truth. A 20% cut needs 142, and 85% needs 22. There are four segments with overlapping cutoffs.
- **The fragile cells can't be resolved.** For a 90% interval to exclude zero at today's estimate, variance must fall by 95-99% (78% for cobalt D150). The best defensible cut there is 61-85% for borealis D150, and it moves the estimate as well.
- A test that can't detect a useful gain, and couldn't change a cell, only spends another look at the data.

## Not determined

- Whether newer users' value after D60 will match older users'.
- True tail rates and sizes, or whether segments share them.
- Real standard errors in the fragile cells. A bootstrap can't include a loss nobody has had yet, so every SE here is probably too small.
- Whether D30 values of users 30-42 days old are complete. The lag affects official X̄_N slightly.
