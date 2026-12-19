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

---

# Model research phase

2026-12-19. Full history: `experiments.md`. Code and charts: `notebooks/modeling.ipynb`.

## In plain words

**What have we learned about how value arises?** Most people play once and leave. Six or seven in ten have settled by the end of the first month and barely matter afterwards. Everything later comes from the rest, and a few of them win or lose fortunes. The average follows those few.

**Can we forecast it?** We pretended it was one to four months ago, made forecasts, and checked them against what happened. No method clearly beat "assume nothing more happens". That doesn't mean nothing happens: the test is like weighing a letter on a truck scale. It would notice a large change but often miss a moderate one.

**Why does the current method go wrong?** It never lets the curve fall. One lucky spike lifts the line for good, and the straight line then climbs from there.

## Mathematical assumptions

| Assumption | Verdict |
|---|---|
| Activity fades with age | Supported: decay exponent 0.50 (0.46 to 0.56) |
| Value per active user is constant | Contradicted in dune; undecided elsewhere |
| Growth is a straight line | Rejected by the bias test in aurora and cobalt, which is moderate evidence. On A/B curves it has the lowest typical error |
| Growth is zero after the base | Unlikely in aurora (undershoots by 6.2); undecided elsewhere |
| Net value never falls | Not supported; enforcing it inflates forecasts |
| Cohorts are interchangeable | Rejected for activity; undecided for the mean |
| Segment shape transfers between markets | Not shown |
| Bootstrap intervals are calibrated | No |

## What is recommended

> Superseded by the decision review at the end of this file, which uses the assignment's maturity rule.

| Region | Cells | Use | Why it makes sense |
|---|---|---|---|
| Observed | 41 | Raw mean of settled users | It needs no growth assumption, though it covers older cohorts only |
| Scenario, four main segments | 14 | Flat, slowing and straight-line growth, side by side | Each is a stated "if"; none was validated |
| Scenario, ember and fjord | 34 | Market A or B's curve, labelled as another market | No supported Market C value exists |
| Unsupported | 47 | Blank | Grove and harbor everywhere; aurora from D270, borealis from D300, cobalt from D210 |

**Improvement over baseline.** Average error against production falls from 22.0 to -0.5 (flat) or 1.1 (log), and RMSE from 28.2 to 11.2 or 13.8. No growth model improves on flat with any confidence. Flat's small average hides errors that offset: -6.2 in aurora, +11.8 in cobalt.

## Uncertainty by source, in VTD at the last settled horizon

| Segment | Estimate | Sampling (90% half-width) | One user | Mature vs paired cohorts | Growth model, 60 days on | A vs B, 60 days on |
|---|---|---|---|---|---|---|
| aurora D150 | 18.3 | 7.1 | 2.3 | 6.9 | 9.5 | 4.1 |
| borealis D150 | -28.7 | 89.5 | 52.0 | 36.8 | 2.5 | - |
| cobalt D120 | -6.8 | 26.9 | 11.6 | 0.3 | 6.7 | - |
| dune D210 | 42.3 | 26.0 | 12.6 | 3.2 | 7.3 | 4.6 |

Sources overlap, so they must not be added. Borealis is observed but too uncertain to give even the sign.

## Assignment requirements

| Requirement | Status |
|---|---|
| Observed VTD and FTD count at every horizon | Done: `official_mean` and `official_n` in `results/reliability_map.csv` |
| Assess support and sparsity | Done |
| Evaluate Markets A and B | Done: scenarios only |
| Decide how each value is produced | Done as a proposal; awaiting review |
| Quantify extreme values | Done |
| Explain uncertainty and limits | Done |
| Notebook, summary and prompt record | Notebooks and prompt record done. **The written summary and final notebook are not started** |

## Needs data, not modelling

- The two extract dates.
- Transactions and adjustment records, to tell real extremes from errors.
- More time observed, above all for aurora and cobalt.
- More users in ember, fjord, grove and harbor.
- User-level data for Markets A and B.
- The error the business can accept.

## Agents in this phase

| Agent | Question | Method | Outcome |
|---|---|---|---|
| Independent validator | Is the backtest right? | Rebuilt it from the spec, then tested the test suite with deliberate faults | All 222 errors matched; five defects fixed |
| Red-team | Can the conclusions be broken? | Simulated markets from real tails, user removal, alternative intervals | Decision survived; six claims corrected |

---

# Decision review

2026-12-19. **Superseded where it differs from the final phase below:** dune D360 no longer has a single value, ember D7-D60 is history and not a recommendation, and scenario ranges are wider. Draft charts: `notebooks/decision_review.ipynb`.

## In plain words

**What changed.** We had been stricter than the assignment about who counts. One user with a loss of 29,014 was three days short of our stricter rule, so cobalt's D150 value read 6.6 instead of -37.8. Nobody decided to remove that person; the rule did it quietly. The assignment's rule now leads everywhere.

**What the data supports.** Think of judging a restaurant by its average bill. With 500 diners you usually get a fair idea, unless one of them ordered for a thousand. In six cells one user decides whether the average is above or below zero. We report those averages but don't plan on them.

**Why slowing growth.** Aurora and dune have kept growing, a little less each day. Continuing that pattern is the smallest step beyond the data. It is an assumption, not a proven law.

**What other markets can tell us.** They can show that growth continues in aurora and dune. They can't say how much, because A and B disagree: for aurora D210, A implies 36 and B implies 57.

**Why not a cleverer model.** The doubt sits in the starting level, not the curve. Dune's starting range is about 49 wide; the choice between slowing and no growth moves D360 by 4.4.

## Decision matrix

| Segment | From Market C directly | Support ends | Use of A and B | Beyond support | Main risk |
|---|---|---|---|---|---|
| aurora | Usable D7-D180 | D180 (615 users) | A supports modest growth to D240; B overshoots | Conditional: D210 32.0 (17 to 50), D240 33.1 (17 to 57). Range only at D270, blank after | If B's path is right, D210 is 57 |
| borealis | Usable D7-D50. D60-D150 reported only | D150 (1,080) | A supported to D270, but the starting level is unknown | Ranges D180-D270, blank after | One user moves D150 from 22.4 to -3.7 |
| cobalt | Usable D7-D90. D120-D150 reported only | D150 (643) | A stops at D60: no help | Ranges D180-D210, blank after | One user moves D150 from 7.3 to -37.8 |
| dune | Usable D7-D210 | D210 (643) | A and B reach D360; A is close to Market C's own oldest users | Conditional: D240 43.6 to D360 47.0 (20 to 74) | Wide starting range; D360 is 150 days out, past the tested 120 |
| ember | Conditional D7-D60, its own mean of 380-393 users | Never reaches 500 | Can't be tested; Market C falls below zero at D90 while A and B rise | Ranges D90-D360 | Using A or B could overstate value |
| fjord | Too noisy: one user moves D60 from 8.6 to 30.1 | Never reaches 500 | B only, and can't be tested | Ranges D7-D330, D360 blank | B doubles from D330 to D360 |
| grove | 71 users | Never | A never exceeds 113 users | Blank | Any value would rest on too few users |
| harbor | 19 users | Never | B supported to D270, with no link to Market C's level | Blank | Same |

**Totals:** 37 usable, 6 reported only, 14 conditional, 33 ranges, 46 blank.

## Assumptions each value needs

- **Observed:** older users represent newer ones. Activity already differs between cohorts in aurora, borealis and dune.
- **Conditional, aurora and dune:** growth keeps slowing with the logarithm of age. This shape failed the frozen rules overall.
- **Conditional, ember:** 380-393 users are enough to plan with, despite the 500 rule.

## Departures from the production method

| Rule | Effect at the last supported horizon or D360 | Decision |
|---|---|---|
| Curve never falls | Lifts cobalt D150 from -37.8 to 14.1 and borealis from -3.7 to 4.5 | Not used: it hides losses |
| Straight line | Aurora D360 74.4, dune 58.1 | Not used: it overshot in backtests |
| Never below zero | No effect once the curve can't fall | Not used: negative value is real |

The production curve is kept in the table as a baseline.

## Compliance checklist

| Requirement | Status |
|---|---|
| 1. Observed VTD and user count, `days_observed >= n` | Met for all 136 cells; 37 have no mature users, so no mean |
| 2. Support and sparsity | Met: 43 cells reach 500 |
| 3. Evidence from A and B | Met: only observed cells with 500+ users are used |
| 4. How each value is produced | Met as a draft |
| 5. Extremes quantified, none removed | Met |
| 6. Uncertainty and limits | Met |
| Notebook | Research notebooks done; the final one is not started |
| Written summary | Not started |
| AI prompt record | Met to date |

## Decisions for a person

1. Use ember's D7-D60 values although it has fewer than 500 users?
2. Accept conditional values for aurora and dune, or stop at the observed range?
3. Is dune D360 acceptable, 150 days past support?
4. What error can the business accept?
5. Can the data owner explain the 13-day lag and confirm the extreme users?

---

# Final phase: behaviour and decision quality

2026-12-19. **The six planning values here were later withdrawn; see the final decision review below.**

## In plain words

**Observation.** Two in three users stop changing early. A small, active group creates nearly all later movement.

**Data-generating process.** Think of a town where most people buy one lottery ticket and a few buy every week. Knowing who buys every week tells you who will have big wins *or* big losses. It doesn't tell you whether the town ends up ahead.

**Mathematical principle.** Growth = chance of change x average change. Early behaviour predicts the first part well. The second part carries 97-100% of the variance, and its sign is nearly unpredictable.

**Validation.** Learning from older users and testing on newer ones, early behaviour cut the error in log movement by 43% and did nothing for the average.

**Recommendation.** Keep the plain average where enough people support it. Extend it only a little, where growth has been steady. Say "we don't know" elsewhere.

## Why each method was kept or dropped

| Method | Information it uses | Decision and reason |
|---|---|---|
| Mean of mature users | Everyone old enough | Kept: it is the quantity asked for |
| Slowing growth | The segment's own history | Kept for 6 cells: small step, stable start, within the tested lead |
| Same users, step by step | All users at every age | Shown as a check: steadier in places, but assumes cohorts grow alike |
| Market A | Another market's growth | Check and upper range for aurora and dune |
| Market B | Another market's growth | Dropped as a guide: much too steep |
| Production line | A straight line through a running maximum | Baseline only: overshot in past tests |
| Behavioural groups | Early activity | Explanation only: no help with the average |
| Separate tail model | A few extreme users | Dropped: too few to estimate a rate |

## Agents in this phase

| Agent | Question | Method | Finding | Decision |
|---|---|---|---|---|
| A, features | Do early trajectories carry information? | 15 features, 8 outcomes, corrected for multiple tests | Yes for activity and size; weak for direction | Shown in the final notebook |
| B, estimation | Can features sharpen the mean? | Variance formulas and bootstrap | No; gains need doubtful assumptions | None integrated |
| C, validation | Do A and B hold up? | Own code, leakage tests, older-to-newer prediction, power | Numbers match; three claims reworded; range flaw found | Wording and ranges corrected |

## Data that would settle the open questions

| Question | Data needed |
|---|---|
| Is a large early movement a large bettor? | Stakes and bet counts |
| Are gaps inactivity or unchanged balances? | Logins and betting timestamps |
| Is a negative value a win, a withdrawal, a bonus or a correction? | Settlements, deposits, withdrawals, bonuses, adjustments |
| Are the extremes genuine? | Transaction audit of about 8 users |
| Why do values stop 13 days early? | Extract and refresh dates |
| Do newer users grow like older ones? | More elapsed time, acquisition dates |
| Does A or B apply? | User-level data for both |

## Objective criteria that changed

Criterion 6 in `OBJECTIVE.md` asked every non-observed value to pass the adoption rules. The six planning estimates didn't. **The final decision review withdrew them, so the criterion is now met.**

---

# Final decision review

2026-12-19. Current values: `results/recommendation.csv`.

## What was found and done

| Finding | Type of change | Action | Why |
|---|---|---|---|
| No past test starts as late as any of the six planning estimates | Status | All six became scenarios | "Within the tested lead" ignored the starting age |
| Dune users already at D240 average 36.2; the plan said 43.6 | Status | Scenario; fact added to the summary | The other 166 users would each need +10 VTD; slowing growth implies +1 |
| Aurora D240 is 33 or 43 under two equally accurate assumptions | Status | Scenario | The number was a choice, not evidence |
| The growth rate shown was not the one tested | Number (up to 0.5) | Code and test fixed | Evidence must match what it supports |
| "3.8 against 7.2" is error in growth, not in the value (11.0 against 13.8) | Wording | Corrected | It implied too much precision |
| "Following the same users" was wrong for 25.1 | Wording, new chart | Now "chained steps"; fixed group shown too | The users differ at each step |
| Tolerance used half-width and mixed two kinds of range | Number | Farthest end, observed values only | Intervals are lopsided |
| The whole production method, not its straight line, overshot by 22 | Wording | Corrected; the line alone overshot by 5 | Wrong attribution |
| Market A fitted no better than Market C's own curve, and other segments fitted as well | Assumption | Eligibility rule removed; A is a case only | It added no measurable information |
| Planning ranges left out Market B and the cell's own interval | Number | One rule for every scenario | Same claim, same construction |
| The notebook couldn't run from the three deliverables | Packaging | README, file list and package command | An evaluator must be able to run it |

## Where the agents disagreed
- **A** would withdraw all six, because of test coverage. **B** would keep all six with warnings. **C** would withdraw all six, because of the starting levels.
- **Decision: withdraw.** C's dune evidence decided it: the published number disagreed with people already observed. In aurora nothing observed supports any growth rate past D200.
- **Best argument against:** in dune, every modest growth case lies within about 4 VTD, so a single number would be convenient. The named cases keep that information without implying it was tested.

## Rejected suggestions
- Keep dune D270 and D300 only. Growth fits there, but the level problem is the same.
- Drop the wide ranges altogether. They stay in the table, and the summary calls them undetermined.
- Delete old notebooks. They are history; the README and `results/README.md` label them.

## Interview preparation
Ten questions with full answers are in `research/final_review_c_findings.md`. They were written before the six values were withdrawn.

## Editorial review

2026-12-19. Wording only; every number and status is unchanged. Where earlier notes are stronger, these apply:
- **Dune D240:** the 502 users nearest that horizon average 36.5 on their latest eligible values. This is today's status, not a forecast.
- **Aurora 25.1:** a sensitivity to who is counted, not evidence that newer users are worth less.
- **Behaviour:** it did not reliably improve average growth estimates in our tests. It isn't shown to be useless.
- **Withdrawn estimates:** several weaknesses combined. Dune's sparse data challenged the numbers but did not disprove slowing growth.

---

# Data-generating process review

2026-12-19. Notebook: `notebooks/data_generating_process.ipynb`. Plain explanation in Chinese: `docs/MECHANISM_REVIEW_ZH.md`.

**Answer.** Growth is a small difference between gains and losses, made by a minority of users. How often users change is stable and measurable. How much, and in which direction, is not, and that carries nearly all the uncertainty. Part of each curve's shape is a change in who is counted. So past averages can be reported, but no growth shape can be singled out.

| What changed | Detail |
|---|---|
| Values and statuses | Nothing |
| Business limits added | Dune is 14% of users observed 120+ days but 0.6% of arrivals in the last 60 days. Segments shouldn't be ranked on raw averages |
| Growth assumption qualified | Log is one of several shapes that fit, partly because aurora's losses grew |
| Behaviour qualified | Direction is weakly predictable (AUC 0.61). Average growth still isn't |

## Claims the lead did not accept as reported

| Agent | Claim | Why |
|---|---|---|
| A | Aurora's growth is nearer Market B than A | True only to D120. One user and the choice of cohort decide it. To D150: 12.1 against 8.8 (A) and 55.0 (B) |
| A | Dune's extra idleness disappears for matched arrivals | The point estimate does, but with 143 users the original gap isn't excluded |
| B | Losses become rarer too | Aurora yes, dune no |
| C | Gain or loss can't be predicted | Only early net change was tested. Change count predicts it weakly |
