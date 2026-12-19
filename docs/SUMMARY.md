# Market C: recommended VTD curves

**Recommendation.** Use Market C's own observed averages where at least 500 mature users support them and no single user decides the sign (37 of 136 values). Extend only aurora to D240 and dune to D330, assuming growth keeps slowing (6 planning estimates). Leave the rest as ranges or blanks. **No value beyond the observed data is a validated forecast.**

## Approach by segment (VTD per user)

| Segment | Recommended from data | Planning estimate (range) | Not recommended |
|---|---|---|---|
| aurora | D7 2.6, D30 7.1, D90 24.7, D180 30.7 | D210 32.0 (17 to 50), D240 33.1 (17 to 57) | D270 range only; D300+ blank |
| borealis | D7 2.0, D30 4.5, D50 4.3 | None | D60-D150: one user sets the sign (D150: -3.7, or 22.4 without them). D180-D270 range only; then blank |
| cobalt | D7 5.1, D30 11.3, D90 11.8 | None | D120-D150: same problem (D150: -37.8, or 7.3). D180-D210 range only; then blank |
| dune | D7 14.1, D30 21.0, D90 28.0, D210 42.5 | D240 43.6 (20 to 71), D330 46.2 (20 to 73) | D360 range only: further ahead than any lead we tested |
| ember | None: 393 users | None | D7-D60 reported as history (D60: 5.4); D90+ range only |
| fjord | None: 361 users | None | D7-D330 range only; D360 blank |
| grove, harbor | None: 71 and 19 users | None | Blank |

All 136 values, with user counts, ranges and reasons, are in `results/recommendation.csv`.

## How the values are made

- **Observed values** are plain averages of users with `days_observed >= n`. Nobody is removed and negative values stay.
- **Planning estimates** start from the last supported average and add growth that slows with age, at the segment's own past rate. In past tests this roughly halved aurora's error (3.8 against 7.2 for no growth) and cut dune's (5.1 against 6.8).
- **Markets A and B** are checks, not sources. Market A's past growth resembled aurora's and dune's. Market B's was far steeper. Ember's and fjord's data are too noisy to test either.
- **We depart from the production method.** Its "never falls" rule would turn cobalt's D150 from -37.8 into 14.1. Its straight line overshot in past tests, by 22 VTD on average, or 12 without one user.

## What user behaviour shows

- **Early activity predicts later activity.** Of users with no value change between D7 and D30, 10% change later. With three changes, 88% do.
- **A few users create most movement.** The 12% with the largest early movement produce 77% of later movement, including most large gains *and* most large losses.
- **It doesn't tell us the average.** Early behaviour did not improve predictions of net growth, so it explains the uncertainty without reducing it. No behavioural factor was added to the method.
- VTD can't show betting volume, engagement or cash-outs. Those need transaction records.

## Main risks

| Risk | Size |
|---|---|
| One extreme user | Moves cobalt D150 by 45 VTD and borealis D150 by 26 |
| Newer users differ from older ones | Following the same users puts aurora D180 at 25.1, not 30.7 |
| Growth follows Market B | Aurora D210 would be 57, not 32 |
| Wide starting range | Dune D210 is 20 to 69; better curves can't fix this |

## Assumptions and limits

- Older users represent newer ones. Activity already differs between them in aurora, borealis and dune.
- The slowing-growth shape **did not pass** the validation rules set before testing. We chose it for aurora and dune after seeing the results, as practical judgement.
- All tests reuse the same Market C data, so none is independent proof.
- Observed values carry 90% bootstrap intervals, probably too narrow. Ranges on planning estimates and scenarios show sensitivity, not probability.
- Recorded values seem to stop about 13 days early. The effect is under 1 VTD to D30 and small next to sampling error after that. The cause is unconfirmed.

## Decisions for the business

1. **What error is acceptable?** At ±10 VTD, 22 of the 37 observed values qualify and no planning estimate does. At ±30, all 43 do.
2. **Are the extreme users genuine?** Checking about 8 accounts would do more for borealis and cobalt than any model.
3. **Can the 13-day gap be explained?**
4. **When to refresh?** As more users mature, aurora, borealis and cobalt gain supported horizons without any modelling.
