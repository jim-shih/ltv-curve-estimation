# Research notes: exploration phase

Combined record of three research agents and the lead's review, 2026-12-19. Full write-ups, including mechanisms, competing explanations and tests for every finding, are in `research/ws*_findings.md`. **Where they differ, this file is correct.**

*Settled* means `days_observed >= n + 13`.

## In plain words

Imagine guessing the average winnings of people leaving a casino. Almost everyone leaves a few coins down or up, but one in a thousand leaves with a fortune or a ruinous loss. Your average depends mostly on whether you happened to meet one of those people. Asking 500 people instead of 100 doesn't help much.

That is Market C. Four more things make it harder:

1. **The till closed early.** The records stop about 13 days before the date on the label. Some people counted as "seen for 180 days" have only 167 days of results.
2. **Most people go home.** More than half never change after the first week. A shrinking group creates later value, so growth probably slows. A straight line assumes it never does.
3. **The early crowd was different.** Only the first arrivals have been watched for long, and in some segments they were more active than recent ones.
4. **The neighbours disagree.** In Market B, value grows much faster than in Market A for the same segment. Two neighbours who disagree can suggest a range, but can't tell you your own number.

So we can describe what has happened fairly well, say which numbers are fragile, and offer labelled scenarios. We can't yet give a trustworthy D360 number.

## Workstream 1: statistical properties and reliability

**Question.** How reliable is each raw mean, and are extremes real?
**Method.** Influence analysis, tail estimates, simulation with known truth, permutation tests. Code: `research/ws1_statistics.py`.

| Finding | Evidence | Status | Competing explanation | Implication |
|---|---|---|---|---|
| Values stop 13 days early | 0 changes in 13,150 user-intervals under 13 days | Established; cause unknown | Late settlement, or `days_observed` counted from an earlier event | Use settled users for values |
| Few users set each mean | 16 of 43 cells fragile; 3 or fewer users move 41 by 25% | Established | None needed | 500 users is a count rule, not precision |
| Variance may be infinite | Tail index about 0.9-1.5 | Hypothesis | Capped tail or finite mixture | Intervals are lower bounds |
| Extremes: real or errors | No duplicates or mirrored pairs; user_04812 lost 27,698 in one interval | Not identifiable | Large win, adjustment or error | No data-based reason to remove anyone |
| No interval is dependable | "95%" normal intervals cover 61-97% in simulation | Established in simulation | Depends on the assumed tail | Report several views |
| Winsorising isn't neutral | Typical error 4.0 vs 5.5 (raw) if tails balance; 17.1 vs 10.1 if gains dominate | Established in simulation | Tail balance can't be measured | Sensitivity only |
| Monotonic smoothing biases upward | +6 to +21 at the last horizon if truth is flat | Established in simulation | True curves may rise | Do not enforce |

## Workstream 2: mechanisms and transfer

**Question.** How does value build up, and what carries over from A and B?
**Method.** Split value change into activity and size of change; compare cohorts; compare supported A/B cells. Code: `research/ws2_mechanisms.py`.

Only net value over time is supplied. Deposits, sessions, true retention and zero-net activity are **not identifiable**. "Active" means net value changed.

| Finding | Evidence | Status | Competing explanation | Implication |
|---|---|---|---|---|
| Activity fades | Same users: 22% active per 30 days at D30-60, 14% at D120-150 | Established | Same users active less often | Leans against linear growth |
| A minority creates later value | 57% never change after D7; top 1% make 68% of D30-120 movement | Established | None needed | Model activity and size separately |
| Activity persists by user | 67% active after an active window, 4% after an idle one | Established for adjacent windows | Partly spillover across window edges | Early activity may split users |
| Cohorts differ | D30-60 activity: aurora 23.6% vs 15.8%, borealis 20.7% vs 13.4%, dune 10.6% vs 22.9% | Established for activity | Calendar effects | Long horizons describe older users |
| Small values are round amounts at a daily rate | 17.5% on a round grid vs 0.08% placebo | Pattern established | Fixed fee or bonus | The median reflects deposit sizes, not expected value |
| Direct A-to-B transfer fails | Error factor 1.76 with the right segment, 1.80 with a wrong one | Established for four pairs | Smoothing in A/B | References are scenarios |
| Segment order may transfer | With B's extra steepness removed, the true pairing ranks 1st of 24 | Hypothesis | Chance: four pairs, overlapping horizons | Not usable yet |

**Why markets differ** can't be determined: A and B have no user-level data.

## Workstream 3: mathematics and literature

**Question.** Which methods apply, and how do they fail here?
**Method.** Derivations, primary sources, synthetic checks. Code: `research/ws3_theory.py`; citations in `research/ws3_findings.md`.

| Finding | Evidence | Status | Implication |
|---|---|---|---|
| Maturity weighting adds nothing | Algebraically identical to the mature mean | Established | Drop it |
| Paired increments remove early cohort bias only | Simulated bias, late drift: 2.8 vs 5.0 | Established | Use as a check |
| Net value need not rise | Growth = active share × value per active user, which can be negative | Established | Monotonicity is an assumption |
| Linear fit overshoots if growth slows | D360 error +17% to +121% across slowing shapes | Established; true shape unknown | Scenario, not default |
| H5 can't be tested here | Needs precision 0.075; aurora 0.36, dune 0.29 | Established | Close the M3/M4 route |
| Two markets can't pin down a third | 80% range: a factor of 2.4 to 8.8 each way | Established if markets are exchangeable | Scenarios only |
| Four segments can't rank methods | Equal challenger adopted 31% of the time | Established | Backtest to reject, not to choose |

## Lead review

**Recomputed independently and matched:** value lag, eligible and fragile cell counts, variance shares, standard-error counts, activity decline, never-changed share, top-1% share and cohort activity (aurora, borealis and cobalt; dune not rechecked).

**Changed after review**
- *Recency effect withdrawn.* Workstream 2 found recent activity mattered more than earlier activity (37% vs 18%). With a 30-day gap it disappears (22% vs 19%, p = 0.54).
- *Infinite variance* reduced from "probable" to hypothesis. Workstreams 1 and 3 disagreed; the data can't settle it.
- *Daily unit range.* The quoted 0.927-0.971 omits poorly fitted days, the lowest being 0.868.

**Added by the lead**
- *Growth slows in dune.* For the same users, daily growth in D90-150 is 0.11 lower than in D30-90 (0.03 to 0.21), and 0.07 lower without the top user (0.02 to 0.13). The other three segments are undecided. One result from four tests.
- *Estimators disagree.* Mature mean vs paired increments at the last settled horizon: aurora 18.3 vs 25.2, borealis -28.7 vs 8.0, cobalt -6.8 vs -7.1, dune 42.3 vs 39.1. Borealis's gap comes from how heavily one user counts.

## Prioritised hypotheses

1. **The value lag is an extract-date mismatch.** Cheapest to settle and affects every cell. *Refuted by:* the data owner's dates.
2. **Growth slows as users stop.** Decides how to extrapolate. *Refuted by:* constant daily growth over longer windows.
3. **Newer cohorts are worth less in aurora and borealis.** Decides whether the curve applies to new users. *Refuted by:* equal paired increments across cohorts.
4. **Segments share relative growth once market steepness is removed.** Would make A/B useful. *Refuted by:* a fifth shared segment, or Market C once more users mature.
5. **Extremes are genuine behaviour.** Decides how to treat the tail. *Needs:* transaction records.

## Not checked
- Whether the 13-day lag affects Markets A and B, or Market C beyond D210.
- Tail behaviour within each segment.
- Interval coverage at the small segments' sample sizes.
- Several patterns were found and measured in the same data, without correction for multiple comparisons.
