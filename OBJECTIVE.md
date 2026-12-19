# Objective

Recommend a cumulative Value to Date (VTD) curve through D360 for each of Market C's eight segments, at 17 horizons (136 cells). Each cell gets a value or a reasoned blank.

## Research questions
1. What has Market C actually shown, among users mature to each horizon?
2. Which cells are supported, and which are too immature, too sparse or too dependent on a few users?
3. Do the A/B curves carry usable information about Market C's unsupported horizons?
4. Which source should each cell use, and how uncertain is it?

## Target estimand
For segment *s* and horizon *n*, the mean cumulative VTD per FTD user:

> θ_s(n) = E[ V_i(n) | user i is a Market C FTD in segment s ]

- It is a **mean**, because users × mean = total value. A median or trimmed mean answers a different question and is used only as a diagnostic or a labelled adjustment.
- The data identify E[V(n) | days_observed ≥ n], which covers **older cohorts only**. Reading it as θ_s(n) assumes cohorts are exchangeable (H3 in the protocol).
- Applying it to future acquisitions is a further assumption that this data cannot test.

## Deliverables
1. Reproducible notebook: analysis, checks, charts, reasoning.
2. Concise written summary: approach by segment, main risks and assumptions.
3. Record of AI prompts used.

## Constraints
- Supplied data only.
- Maturity rule: `days_observed >= n`.
- Production support threshold: 500 FTDs.
- Extremes are not removed without justification.
- Simple and well supported beats complex.

## Acceptance criteria
| # | Criterion | Pass condition |
|---|---|---|
| 1 | Maturity | Overwriting every immature value with a sentinel changes no output |
| 2 | Production method | Our implementation reproduces all 25 extrapolated A/B cells within ±0.02 |
| 3 | Completeness | All 136 cells have a value or blank, plus FTD count, source, evidence grade, and an interval or reason |
| 4 | Reference hygiene | No recommendation rests on an A/B cell that is extrapolated or has fewer than 500 FTDs |
| 5 | Extremes | Every observed cell shows its mean with and without its most influential user |
| 6 | Method choice | Each non-observed value cites the backtest that permits it, under the protocol's adoption rules |
| 7 | Reproducibility | `just run` succeeds from a clean kernel; two runs give identical tables |
| 8 | Communication | Summary is at most two pages and usable without the notebook |

## What cannot be validated
- **Market C at D360.** No segment has 500 mature users there. Dune has 116, harbor 5, the others none.
- **Any horizon past a segment's support.** Backtests test the method on earlier horizons, not these values.
- **A/B uncertainty.** There is no user-level data or standard error, and smoothing has hidden the raw values.
- **Cohort versus age effects.** Long horizons are seen only for early cohorts.
- **Whether extremes are errors or real.** Nothing in the data tells us.
- **How often extremes recur.** One user in thousands does not identify a rate.
