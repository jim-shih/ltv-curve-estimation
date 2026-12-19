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

## Iterations 1-8: results of the planned experiments

All ran once, on the frozen harness. Numbers come from `results/`.

| ID | Result | Decision |
|---|---|---|
| E1 growth shape | Flat has the lowest loss of the models eligible for use (3.0), then log (4.2), sqrt (11.5), activity (11.7), linear (35.7), production (113.8). Production overshoots by 22.0 VTD on average | **No model adopted.** Growth shapes become scenarios |
| E2 A/B shape | No shape wins 6 of 8 curves. Straight line has the lowest typical error (median 16%), log 29%, flat 40% | One common shape rejected. A straight line stays as a scenario |
| E3 value per change | Constant in aurora, borealis and cobalt as far as can be seen. Falls in dune by 27.8 (5.8 to 56.8). Users unchanged from D7 to D30 gain between -0.5 and 1.3 from D30 to D120 | The activity model's assumption fails in dune. The split by early activity is kept as a finding |
| E4 cohort-aware | Loss: mature mean 69.5, paired increments 45.7, reweighted 40.9. Both intervals include zero | **Not adopted.** Paired increments are reported as a check |
| E5 tails | Removing one user can flip the sign of borealis growth. One more loss the size of the largest seen would lower a segment's mean by 25 to 54 VTD, more than any growth the non-production models predict | Extremes limit precision more than model choice does |
| E6 steepness | Beats direct transfer (1.29 vs 1.76 at D180) in all four segments, but a market average that ignores segment does as well (1.20 into A, 1.53 into B) | Segment transfer unproven; A/B stay scenarios |
| E7 maturity rule | Nothing adopted at 0, 10, 13, 16 or 20 days | Decision is robust. Which shapes pass the bias test does change |
| E8 intervals | 80% intervals cover 43-65% of backtest cells (76% for the sensitivity-only winsorised model) | Intervals are labelled as probably too narrow |

## Iteration 9: independent validation

- **Why.** The lead wrote both the models and the harness.
- **What.** A new agent rebuilt the backtest from the written spec before seeing the code.
- **Result.** All 222 errors matched to within rounding. No look-ahead or estimand error.
- **Defects found and fixed**
  - The decision logic had no effective tests: eight deliberate faults went unnoticed. All eight are now caught, and a clean control copy passes.
  - Scenario leads ran to 120 days in every segment. They are now capped at the longest lead tested: aurora 100, borealis 110, cobalt 70, dune 120. Three cells became unsupported.
  - Classification did not check interval coverage before allowing a validated class. It does now.
  - The published adoption rate (13-87%) left out the user-removal rule. With every rule on it is **10-80%**.
  - E7 skipped the user-removal rule. It now applies it, with the same result.

## Iteration 10: red-team review

- **Why.** To test whether the conclusions survive a hostile reading. All its tests are post hoc.
- **Result.** The adoption decision survived. These claims changed:

| First claim | Corrected claim |
|---|---|
| Production and linear are "falsified" in aurora and cobalt | Rejected by the bias test as frozen. With the other common interval type they aren't. In simulated markets the test wrongly rejects a correct model somewhere 14-33% of the time |
| Flat is the best model | Not established. Without user_04812, log ranks first (1.46 vs 3.06), though still not adopted |
| Production overshoots by 22 VTD | True, but 12 without that user. In borealis, 26.5 of its 37.7 error comes from the running maximum |
| Market A slows and Market B is straight | Only dune and ember clearly slow in A. No market-wide shape is established |
| Later growth comes from early-active users | Later *movement* does. It is a gain in aurora and dune, undecided in borealis and cobalt |
| Both transfer directions support steepness | They are one test, by algebra |

- **Power.** With true slowing growth of 10 VTD from D7 to D120, flat still ranks first in 33% of simulated markets. "Not adopted" is not evidence of zero growth.

## Rejected models and negative findings

- Straight-line production method: overshoots on Market C.
- linear, sqrt, log and activity growth: none met the rules.
- activity_winsor: lowest loss of all (1.4), but it changes the estimand, so it can't be adopted.
- Reweighting by early activity: not shown to beat the mature mean.
- Segment-level transfer from A or B: not shown.
- Not built: purchase-based lifetime value models (no transactions), partial pooling across markets (two references), separate models per user type (the tail decides the result, not the split).

## Why the research stopped after 10 of 12 iterations

- The main limits are tail noise, time observed and missing records. Another growth shape fixes none of them.
- Every further candidate would be chosen after seeing these results, which would spend the backtest's remaining credibility.
- No separate literature agent was used: workstream 3 had already covered the methods, and no new question arose.

---

# Decision review (post hoc)

Registered before running. These three are the only extra experiments allowed. None can change the frozen adoption result; they inform conditional recommendations only.

| | X1: anchored reference growth | X2: ember and fjord | X3: what the 13-day lag does to official values |
|---|---|---|---|
| **Decision** | May A/B growth support horizons after a segment's last supported value? | Recommend a value, show another market's curve, or leave blank? | Should official means be the headline, including aurora D180 and cobalt D150? |
| **Evidence for** | A is supported to D240 for aurora and D270 for borealis; A and B to D360 for dune | A and B reach D360 for ember, B for fjord | The assignment defines maturity as `days_observed >= n` |
| **Evidence against** | A and B disagree; segment transfer is unproven | Market C has under 500 users at every horizon | Some official values are cut off up to 13 days early |
| **Method** | On the existing 37 backtest cells, add A's, B's or their average growth from base to horizon, in VTD and proportionally. Compare with flat, log and linear on the same cells | Compare official Market C means with A and B at each horizon with at least 100 users | Bound the missing growth: share of cut-off users × at most 13 days × daily growth. Separate it from the effect of who is included |
| **Assumes** | Growth after the base is similar across markets | Segment levels are comparable across markets | Growth within an interval is roughly even |
| **Falsified if** | RMSE is not below flat's in a segment, or the result reverses without user_04812 | The 90% interval for C minus reference excludes zero, or is wider than the reference level (then uninformative) | Missing growth exceeds a quarter of the cell's standard error |
| **Could change** | Conditional recommendations for aurora, borealis and dune | 34 cells | Headline for 43 cells; class of two |

## Results of the decision review

Three agents: A audited compliance, B ran X1 and X2, C ran X3. The lead recomputed the headline numbers of each.

| ID | Result against its criterion | Decision |
|---|---|---|
| X1 | RMSE for Market A's growth vs no growth: aurora 3.8 vs 7.2, dune 4.7 vs 6.8, borealis 16.8 vs 14.1 (reverses without user_04812). Market B overshoots by 15.3 in aurora and 8.5 in dune | A survives in aurora and dune only. B rejected as a growth source |
| X2 | All 25 comparisons have intervals wider than the reference. Seven also exclude zero | Uninformative. References for ember and fjord stay scenarios |
| X3 | The lag exceeds a quarter of the standard error in 9 of 43 cells, all D7-D30; at most 0.8 VTD there | Official means become the headline in all 43 cells |

**Where the lead departed from the agents**
- **B proposed adding Market A's growth to aurora and dune.** The lead used slowing (log) growth from Market C's own history instead.
  - Its error in X1 is about the same: 3.8 and 5.1.
  - After D180, A's aurora growth is 0.2 VTD a day, as steep as the production line that overshot, and A's users fall from 6,622 to 648 over those horizons.
  - In dune, A grows 1.8 from D210 to D360. Log growth gives 4.4; Market C's own 116 users grew 4.5.
- **B's borealis and cobalt ranges left out the level without the one dominant user.** They now include it.

**Unregistered checks, disclosed.** The same-user dune growth (B and C) and log curves restarted from the official last horizon (lead). Both were seen before the final choice.

**Why it stopped.** All three permitted experiments are used, and the open questions are decisions or missing data.

---

# Behavioural feature investigation (retrospective)

Written before any agent ran. All Market C data has been inspected before, so nothing here is new independent validation. Frozen rules stay as they are.

| | Hypothesis (proposed by the researcher) | What it implies in the data | Rejected if |
|---|---|---|---|
| B1 | Users with larger early value movements follow different paths | Early absolute VTD predicts later absolute change, and possibly later mean change | No relation among users who share the same early-activity status |
| B2 | Some users contribute steadily, others in rare large events | Users differ in how often value changes and how concentrated it is, beyond chance | The spread matches one common process with heavy-tailed amounts |
| B3 | Large gains and large losses come from different processes | Their frequency, timing, or early signs differ | Early features predict both tails alike |
| B4 | High-value users persist differently | Early magnitude predicts later change frequency | No relation beyond early frequency |
| B5 | User mix explains segment and cohort differences | Reweighting to a common mix shrinks the differences | Differences remain after reweighting |

**Limits.** Horizons are 6 to 30 days apart, so a "change" means at least one net change in an interval. VTD is not betting volume, a negative value is not a cash-out, and a change is not a measure of engagement.

**Rules**
- A feature uses values up to its cutoff only. Outcomes start after it. Users must be mature for the whole window.
- "New" information means beyond early VTD and the existing D7-D30 change split (E3).
- Agents A and B explore and assess feasibility. At most three experiments (F1-F3) may follow, registered after that.

## Results of the behavioural investigation

**Agents.** A explored features, B studied estimators, C rebuilt both sets of results with its own code. The lead recomputed the main numbers of each. All of it is retrospective.

| | Verdict | Evidence |
|---|---|---|
| B1 larger early movement, different path | **Supported for size. Undetermined for the mean** | Rank correlation with later movement 0.42. Gap in mean growth +81 (-10 to 179) |
| B2 steady versus rare large events | **Partly contradicted** | Frequency varies far more than chance (aurora 5.9 vs 1.2). But frequent changers also have the larger changes, so "rare but large" is not a visible group. Neither momentum nor fixed user types alone fits |
| B3 gains and losses have different causes | **Not identifiable** | The same early features predict both (AUC 0.93 gains, 0.86 losses) |
| B4 high-value users persist longer | **Weakly supported** | 0.18 beyond early activity, near zero in dune |
| B5 user mix explains differences | **Partly, for activity only** | Reweighting cuts the older-newer activity gap from 8.3 to 3.7 points in aurora and 6.1 to 1.8 in borealis. Mean gaps barely move |

**Feature feasibility.** All features use values up to D30, so all are available at prediction time, and all are cheap to compute.

| Factor | Possible mechanism | Competing explanation | Mathematical implication | Added value and reliability | Assumption needed | Effect on recommendation | Class |
|---|---|---|---|---|---|---|---|
| Number of early changes | Lasting user habits | Momentum | Raises the chance of later change | Cuts out-of-sample error in log movement by 43% (known split: 27%); raw VTD about 2%; mean none. Reliable | Same habits across cohorts | None | Explanatory |
| Recency of last change | As above | Follows from frequency | As above | Similar to change count; adds little to it | As above | None | Explanatory |
| Early movement or absolute VTD | Personal scale | One process with varied scale | Raises later variance | 0.42 with later movement; mean gap rests on a few users | Equal growth within groups | None | Explanatory |
| Concentration, sign reversals, per-user slowing | Event-like behaviour | Few active intervals force it | Unclear | Little or none once the others are known | - | None | Unsupported |
| Segment-level slowing | Fading activity | User mix | Growth adds less each day | Failed frozen rules; about half the error of no growth in aurora | Slowing continues | Already used for 6 cells | Scenario and planning |
| Strata, own shares | - | - | Identical to the mean | Variance ratio 1.00 | None | None | No gain |
| Strata or mix, all-user shares | Changing user mix | Cohorts differ within groups | Reweights group means | Ratio 0.62-0.82 in aurora and borealis, about 1 elsewhere | Equal group means across cohorts; doubtful | None | Sensitivity |
| Paired steps | - | Cohort differences | Uses all users' early values | Ratio 0.53 at aurora D150; worse at aurora D180 and cobalt D120 | Equal growth across cohorts | Shown beside official means | Sensitivity |
| Control variate, fitted slope | - | - | Best ratio is 1 - f x correlation squared | One user sets the slope in cobalt | Stable slope | None | Unsupported |
| Tail decomposition | Separate tail process | Same process | Mean = body + gain rate x size - loss rate x size | 8 user-crossings beyond 5,000 in four segments | Segments share tails | None | Sensitivity |

**Experiments used: 0 of 3.** Pairing and reweighting were already tested in E4. The data can only find a gap in mean growth above about 126 VTD, so no test could change a recommendation.

**Corrections made after C's review**
- "Predicts how much value moves" became "predicts frequency and the rank or log size of movement".
- "Doesn't affect the mean" became "undetermined".
- "Momentum explains most of the spread" was dropped: it forgets too quickly to fit.
- Scenario ranges gained sampling error. Planning estimates now say that their growth shape failed the frozen rules.

---

# Final decision review (retrospective)

Written before the agents ran. This round audits decisions. It adds **no new forecasting candidate**; the frozen rules and their results stay as they are. Everything below is a diagnostic on data already seen.

| Question | Diagnostic | Could change |
|---|---|---|
| Do past tests cover the starting ages and leads of the six planning estimates? | Split the 37 existing tests by segment, origin, target and lead | Status of any of the six |
| Are "same-user" figures really the same users? | Compare the official mean, chained steps and a truly fixed cohort | Wording; the aurora risk |
| What do dune's users past D210 show? | Paired change since D210, with influence of the largest users | Status of dune D240-D330 |
| Does Market A add anything to Market C's own curve? | Compare its errors by origin and lead, and without influential users | The eligibility rule |
| Does the tolerance table measure the right thing? | Half-width against the largest distance from the recommended value | The tolerance table |
| Can someone else run this? | Clean-directory runs with and without saved results | The submission package |

### Results of the final decision review

No new candidate was run. Three agents audited the decisions; the lead recomputed their main numbers from the raw file.

| Question | Result |
|---|---|
| Do past tests cover the six? | No test starts as late. Same-lead tests: aurora 3 and 2, dune 4, 3, 2 and 1. The single 120-day test missed by 6.5 |
| What drives dune's error? | One user. Without user_07420, slowing growth's error falls from 5.1 to 1.4, and no growth's from 6.8 to 2.5 |
| Same users or not? | Chained steps use different users each time. The fixed D180 group in aurora rises steadily: 26.8, 28.8, 30.7 |
| Dune past D210 | Growth of 2.1, 2.5, 2.7 and 4.5 at D270-D360, from 13-21 people. D240 is -2.0, or +0.5 without one loss |
| Does Market A add information? | Not measurably: 3.75 against 3.80 in aurora, 4.7 against 5.1 in dune |
| Tolerance | By farthest end, 4, 16, 22, 32, 35 and 37 of 37 values fit 2, 5, 10, 15, 20 and 30 VTD |

**Outcome.** The frozen rules and results are unchanged. The six planning estimates are withdrawn. No further experiment is proposed: the open questions need more time or records.

---

# Data-generating process review (registered 2026-12-19, before it was run)

**Question.** Which parts of the value process behind Market C's curves are stable and identifiable enough to extrapolate? This is diagnostic work. **No new predictive candidate is registered.**

| Already known | Tested, not adopted | Only hypothesised | Open, and looked at here |
|---|---|---|---|
| 13-day lag; heavy tails; few users decide each mean | Log, square-root, linear, activity and production growth; A/B anchoring | Meaning of round amounts; cause of the extremes | Whether segments differ in mix, in value within groups, or only by noise |
| Share changing falls slowly; early activity predicts later activity | Pairing, reweighting, tail borrowing | Fixed user types against momentum | Signed frequency and size of change, by segment and interval |
| Aurora's D120 peak is mostly composition | Behavioural groups as an estimator | Whether cohort drift reaches later value | Composition against growth, for every segment and step |

| ID | Diagnostic | Could change |
|---|---|---|
| G1 | Segment profiles at common windows; label-permutation test of segment differences | How segment differences are explained |
| G2 | Mix against within-group decomposition of segment gaps, early-observable groups only | Whether segments need different models |
| G3 | Audit of every user beyond 5,000 in absolute VTD, and of the most influential users | Treatment of extremes |
| G4 | Exact split of mean change into gain and loss frequency and size, per interval and per day | Whether slowing growth has a visible mechanism |
| G5 | Official curve change split into who is counted and same-user change | Wording about growth |
| G6 | Assumptions each growth model makes, set against G4 and G5 | Which cases stay in the table |

### Results of the data-generating process review

Three agents, then the lead's own recomputation from the raw file. **No candidate was run, and none is proposed.**

| ID | Result |
|---|---|
| G1 | After correction for 162 tests, 14 of 90 body comparisons stand, all by D60. No raw mean gap does. A gap must reach 52-83 VTD to be found reliably; the largest seen is 45 |
| G2 | Early-group mix explains 2 VTD or less of any segment's growth gap. Aurora's gap is 21.7, of which mix is 0.4 |
| G3 | Eight users pass 5,000. Six were already large at D30; two looked like about 410 and 105 others. Direction was not visible |
| G4 | The share changing per 30 days falls from 22% to 14%, by a third in every segment. Change size is undecided |
| G5 | Aurora D7-D180: 22.5 same-user, 5.6 who is counted. D120-D150 falls 4.5 while the same users gain 2.8 |
| G6 | Log growth fits aurora, but so does an early burst followed by steady growth. Separating them at D240 needs at least 900 settled users |

**Why no experiment.** Every shape with support was already scored in E1. "Burst then steady" was suggested by these data, so they can't test it.
