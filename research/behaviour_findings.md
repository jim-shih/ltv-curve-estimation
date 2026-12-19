# Behavioural features: findings

Retrospective and exploratory. Code: `research/behaviour_features.py` (seeded, about 50 s). Data: `results/behaviour_*.csv`.

**Answer.** Yes for how much a user's value will move, no for how far it moves the mean. Early change count, recency and size predict later movement, in all four segments. None reliably predicts the later mean net value.

## Set-up

- Aurora, borealis, cobalt, dune. Main window: features to D30, outcomes D30-D120, 4,875 settled users, 1,764 of whom changed between D7 and D30. Check: D60 and D60-D150 (2,940 users, 1,119 changed). The check reuses many of the same users, so it is not independent.
- A *change* is a net VTD change between two horizons. Offsetting movements inside an interval are invisible.
- *Large* means net movement of at least 100 VTD (138 gains, 78 losses). The alternative is 50. Both were set after seeing how later movement is distributed, but before testing any feature.
- 15 features x 8 outcomes = 120 pairs. Main test: partial rank correlation within segment, among changed users, adjusted for signed and absolute VTD at the cutoff. 68 pairs pass Holm at 5% and 86 pass Benjamini-Hochberg. Five further runs (all users, D60, the 50 threshold, official maturity) repeat the 120 pairs, each corrected separately. Other tables are not corrected for multiple testing.
- Intervals resample users but hold ranks fixed. Seven were repeated with full re-ranking and agree to within about 0.01.
- Rates per day assume value accrues evenly within an interval. Total movement and its daily rate have the same ranks, so only one was tested.

## What predicts what (D30, changed users)

Partial rank correlation with 95% interval.

| Feature | Later number of changes | Later movement | Size, if moved | Gain rather than loss, if moved |
|---|---|---|---|---|
| Number of early changes | 0.51 (0.48 to 0.55) | 0.46 (0.41 to 0.49) | 0.23 (0.17 to 0.29) | -0.12 (-0.18 to -0.06) |
| Recency of last change | 0.51 (0.48 to 0.54) | 0.48 (0.44 to 0.51) | 0.26 (0.21 to 0.32) | -0.16 (-0.20 to -0.10) |
| Early movement | 0.41 (0.37 to 0.44) | 0.42 (0.38 to 0.46) | 0.38 (0.33 to 0.44) | -0.09 (-0.15 to -0.03), fails Holm |
| Absolute VTD (adjusted for signed VTD only) | 0.38 (0.34 to 0.42) | 0.46 (0.42 to 0.49) | 0.49 (0.45 to 0.54) | 0.00 (-0.06 to 0.07) |

- The first three columns keep their sign in all four segments and in older and newer users. They barely move when the 10 users who push each effect hardest are removed, and they repeat at D60 and under the official maturity rule.
- **Little or no added information.** Largest change and volatility are nearly the same as early movement: with the same pattern of changing intervals and the same movement, their added correlation is within 0.03 of zero at D30. Sign reversals, gains, losses and slowing add at most about 0.12, with no effect that repeats clearly at D60.
- **No information.** Concentration, net early growth and D7 VTD are weak or absent on most outcomes.

## Direction and the mean

- Of users whose value moves later, 87% of those with no early change end up with a gain, then 82%, 77% and 70% for one, two and three early changes. This is weak: the correlation is close to zero in aurora (-0.04).
- The positive rank correlation with net movement (0.12 to 0.13) mostly reflects that 74% of later movers gain. More movers means more small gains, not a higher mean.
- Mean net movement of the highest third by early movement, minus the other changed users: +81 (-6 to 175) at D30. Aurora +182 (64 to 341), borealis +109 (-6 to 285), cobalt -171 (-498 to 63), dune +77 (22 to 149). Without dune's 10 largest movers its gap is 3.
- At D60 the pooled gap excludes zero, +64 (26 to 108), and falls to 15 without the 10 largest movers.
- So direction is unresolved. Size is clear: the highest third is 12% of users and holds 77% of later movement, 115 of 138 large gains and 49 of 78 large losses. One middle-third user causes most of the net variance, so its share of variance is only 40%, and 99% without that user.

## Hypotheses

**B1, larger early movements lead to different paths: supported for size, not established for the mean.**
Among users with exactly the same pattern of changing intervals, early movement predicts later size (0.53, 0.48 to 0.58) and total movement (0.35, 0.30 to 0.39). It does not predict direction (0.01, -0.05 to 0.07). *Strongest alternative:* each user has a stable typical amount, so nothing about the path differs except its scale.

**B2, steady contributors versus rare large events: half supported, half contradicted.**
- Users do differ in frequency. In aurora the variance in number of changes is 5.9, against 1.2 (1.1 to 1.3) if all users shared one probability per interval. The other three segments agree.
- Rare changers do not have larger events. Frequency and size rise together (rank correlation 0.36 to 0.43, null about 0). Movement is less concentrated than chance: with two changes the largest is 72% of the total in aurora, against 81%. Cobalt is inside the null at two changes. Users with one or two changes hold 3-4% of the large single-interval changes in aurora, borealis and cobalt, against 11-17% by chance. Dune matches chance (27%).
- *Strongest alternative:* persistence. If a change simply makes the next one more likely, the variance rises to 4.4 (4.0 to 4.8), most of the gap. A longer memory could explain the rest, so fixed user types cannot be separated from momentum.

**B3, gains and losses come from different processes: not identifiable.**
- Early movement predicts both tails: AUC 0.93 for large gains and 0.86 for large losses. The gap is 0.07 (0.02 to 0.12) at D30, but 0.01 (-0.06 to 0.09) at D60. Among changed users only it is 0.11 at D30 and 0.06 (0.01 to 0.12) at D60.
- Large gains outnumber large losses. Both occur in every interval.
- The same users often have both: 76 had a single-interval gain and loss of 100 or more, against 20 to 37 expected among users with equal change counts.
- *Strongest alternative:* one process whose scale differs by user and whose changes are more often positive.

**B4, high-value users persist differently: weakly supported.**
With the same pattern of early changes, early movement still predicts the number of later changes (0.18, 0.14 to 0.23; D60 0.17, 0.09 to 0.25). Dune shows little at D30 (0.07) and nothing at D60. Frequency and recency matter far more. *Strongest alternative:* early movement partly measures changes hidden inside an interval, so it is finer frequency information, not an effect of value.

**B5, user mix explains segment and cohort differences: partly supported for activity, not for the mean.**
Users were reweighted to one mix of early change count and movement.

| Share changing D30-D60, older minus newer | Raw | Reweighted |
|---|---|---|
| aurora | 8.3 points (5.7 to 11.0) | 3.7 (1.5 to 5.9) |
| borealis | 6.1 (3.5 to 9.0) | 1.8 (-0.2 to 3.9) |
| cobalt | 3.3 (-1.6 to 8.1) | 3.8 (0.2 to 7.3) |
| dune | -8.7 (-13.5 to -3.4) | -0.5 (-4.8 to 3.4) |

- Between segments, the two clear gaps against cobalt shrink (5.9 points to 2.1 for aurora and 2.9 for borealis), but dune's gaps to aurora and borealis widen.
- Over D30-D120 the only clear cohort gap in activity is dune's.
- Gaps in mean net movement hardly change: aurora minus borealis 34.6 to 33.1, aurora minus cobalt 45.9 to 41.5. Their intervals are wide.
- *Strongest alternative:* early activity is the same quantity measured earlier. A calendar or cohort effect would shift both, so reweighting shows overlap, not cause.

## Limits

- Cannot be determined: whether later mean growth differs by feature once the few largest users are set aside, whether losses have a separate cause, and whether users have fixed types.
- Ember has 129 settled users at D120. Of its 41 early changers 66% changed later, against 9% of the rest: the same pattern, description only. Fjord has 14 users; grove and harbor were not analysed.
- VTD does not show betting volume, cash-out or engagement, and nothing here should be read that way.

## Files

| File | Content |
|---|---|
| `behaviour_feature_tests.csv` | All feature-outcome tests, by segment and cohort, and without 1, 5 and 10 users |
| `behaviour_groups.csv` | Outcome means by early movement and by number of changes |
| `behaviour_persistence.csv` | Tests with the same early change pattern (B1, B4) and redundancy between features |
| `behaviour_frequency_null.csv`, `behaviour_concentration.csv` | Observed against the null models (B2) |
| `behaviour_tails.csv`, `behaviour_timing.csv` | Gains against losses (B3) |
| `behaviour_mix.csv`, `behaviour_mix_shares.csv` | Reweighting (B5) |
