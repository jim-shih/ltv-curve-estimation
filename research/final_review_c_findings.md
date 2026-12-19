# Final review C: independent review, hiring-manager view and reproducibility

Everything here is a retrospective check on data already seen. There is no new forecasting candidate and no change to the frozen rules. Numbers come from `research/final_review_c.py`, which reads the raw parquet files and imports nothing from `research/`. Run it with `uv run python research/final_review_c.py` (about 3 seconds; two runs give identical output). Tables: `results/review_c_*.csv`.

VTD is per user. *Official* means `days_observed >= n`. *Settled* adds 13 days. Errors are predicted minus actual.

## Verdict

**Strong analysis, not ready to send as three files.** The maturity rule, counts, means and blanks are right: all 136 cells matched my rebuild. Three things need work before submission:

1. The notebook can't run from the three deliverables alone.
2. The six planning estimates should become scenarios.
3. One number in the summary is credited to the wrong method (the 22 VTD overshoot).

**As a hiring manager, before reading any internal file,** I would have moved this candidate forward. Good signs: negative values kept, production method rebuilt, blanks used, limits stated plainly. My doubts then were:
- Dune's 43.6 to 46.2 sits above Market C's own averages at the same horizons (36.2, 34.2, 34.3 and 39.5, on 183 to 477 users), and the summary doesn't say so.
- The aurora estimates have no users behind them.
- Ranges such as -190 to 75 can't support a decision.
- Nothing tells me how to run the notebook.

## 1. The six planning estimates

**All six should become scenarios, with slowing growth shown as one named case.** I agree with A's decision, mainly for a different reason: each estimate adds growth to a starting level that the other readings put lower. (One exception: for dune, the settled rule gives almost the same start.) Confidence: high for aurora D240, moderate for the rest.

| Reading of the starting level | aurora D180 | dune D210 |
|---|---|---|
| Official mean (used) | 30.7 | 42.5 |
| Chained steps, all users | 25.1 | 38.2 |
| Without the most influential user | 25.9 | 31.7 |
| The 500 or so oldest users, who will be the first group counted at the next horizon | 29.4 | 38.4 |
| Last horizon with 500 settled users | 18.3 (D150) | 42.3 (D210) |

The official mean is still the right *description* of D180 and D210, because the brief defines it. Using it as the base of a *prediction* asks more of it.

| Estimate | Verdict | Strongest reason |
|---|---|---|
| aurora D210, 32.0 | Scenario | Nobody is older than 200 days, and the start depends on the maturity rule: the settled start gives 20.8 |
| aurora D240, 33.1 | Scenario; first to go | Slowing growth and Market A growth had equal past errors (3.80 and 3.75) but give 33 and 43 |
| dune D240, 43.6 | Scenario | 477 of the 643 users behind D210 have already reached D240. The other 166 would need to gain 10.1 each to reach 43.6; slowing growth implies 1.1 |
| dune D270, 44.6 | Scenario; best supported | Older users' own growth matches (+2.1 against 2.1), but the level doesn't: those users average 34.2 |
| dune D300, 45.5 | Scenario | Growth matches (+2.5 against 2.9); two tests; same level problem |
| dune D330, 46.2 | Scenario | Growth roughly matches (+2.7 against 3.7); one test, which missed by 6.5; same level problem |

**For dune, the next refresh would probably contradict the plan.** In about 5 days 500 users will have reached D240, and the project will publish their official mean. That group's latest recorded average is 36.5, against a plan of 43.6. If it then grows as the slowing curve assumes, it would read about 37, 38 and 39 at D270, D300 and D330, against 44.6, 45.5 and 46.2. This is arithmetic on users already in the file, not a proposed forecast. One new extreme user could change it.

**Does the evidence separate the six?**
- **By segment, yes, in kind.** Dune has observed growth past its start. Aurora has none.
- **Aurora D240, yes, on growth.** No growth, slowing growth and Market A growth differ by 12 there, and by 2 to 6 elsewhere.
- **Within dune, no.** D240 looks worst only because user_03335 lost 1,228 between D210 and D240. The D270-D330 groups look better partly because that user is 245 days old and hasn't reached them.
- **None of it changes the verdict.** The starting range (17 to 45, and 20 to 69) is far larger than the growth being argued about (1 to 4).

**Where A and B are each right**
- B is right that dune's growth is supported, and that holding 42.5 would lead to nearly the same decision. That is also why a separate "recommended" value adds little.
- A is right that the frozen rules allow only a scenario and that criterion 6 in `OBJECTIVE.md:40` isn't met. I don't treat this as decisive: section 11 is a disclosed, logged amendment.

**If B's policy is kept,** drop both aurora values, log the exception to criterion 6, and print beside each dune value: "older users average 34 to 39; 35 without one user at D330".

**If A's policy is used,** don't reuse the current scenario formula without thought. It would make dune D330 -17 to 120. State one rule in the amendment log first. Listing the named cases next to the starting interval is enough.

## 2. Numerical checks

| Check | Result |
|---|---|
| Counts and means, 136 cells | All match |
| Status follows the written rule, 136 cells | All match |
| 43 supported cells, 6 sign-fragile | Match: borealis D60-D150, cobalt D120-D150 |
| Six planning values | Rebuilt exactly. Range ends within 2.1 (different random draws) |
| Tolerance table | Matches: 6, 16, 22, 34, 36, 37 observed; 0, 0, 0, 0, 2, 6 planning |
| Tolerance by farthest end | 4, 16, 22, 32, 35, 37 observed; 0, 0, 0, 0, 1, 6 planning |
| 37 backtest tests | Match: aurora 3.80 slowing, 7.20 no growth; dune 5.10 and 6.83 |
| Market A/B eligibility | No cell shows an extrapolated value or one under 500 users as evidence |
| Early changes and later change | 10%, 33%, 58%, 88%. Match |
| 12% of users, 77% of later movement | 76% with my definition of "top 12%" |
| Users beyond 5,000 while mature | 8: aurora 2, borealis 3, cobalt 2, dune 1 |

**The checks requested**

| Claim | Verdict | My numbers |
|---|---|---|
| Aurora's error is 3.8 for growth but about 11 for the value | **Confirmed** | 10.98 slowing, 13.82 no growth. Dune 5.04 and 6.90 |
| The recommended growth rate isn't the backtested one | **Confirmed; small in values** | Values move by 0.5 or less. Aurora's error with the recommended rate: 3.38 overall, but 2.09 (not 0.76) at 30 days and 4.81 (not 2.22) at 60 |
| A settled start would lower aurora | **Confirmed** | From D150 at 18.3: 20.8 at D210, 21.8 at D240. Dune barely moves (43.3 to 45.6) |
| Dune depends on user_07420 | **Confirmed** | D210 falls to 31.7, D330 to 34.6. Without them, backtest error falls from 5.10 to 1.36 |
| 25.1 isn't "the same users" | **Confirmed** | The 615 users at D180 average 30.7. The 25.1 chains steps over 6,188 down to 615 users |
| Planning and scenario ranges use different rules | **Confirmed** | All four dune planning ranges leave out part of the cell's own 90% interval. D270: -15 to 103 against a stated 20 to 71 |

**A and B claims I confirmed as well**
- No test starts as late as any of the six estimates. Tests at each lead: aurora 3 and 2; dune 4, 3, 2 and 1.
- Dune without D210 as a target: slowing growth 1.40, no growth 1.80.
- Aurora D120 is 31.9 because 572 users aged 120-149 days average 50.3, or 16.2 without one of them.
- Official minus chained at aurora D120 is 11.6 (3 to 22), clear of zero. At D180 it isn't (-9 to 19).
- The wrong Market A segment predicts as well or better. For aurora: dune's curve 2.65, its own 3.75. For dune: aurora's curve 2.62, its own 4.72.
- If dune's users are followed past D210, the change is -2.0, +2.1, +2.5 and +2.7 at D240 to D330.

**A and B claims I reject or qualify**
- **B: "keep all six".** Rejected, for the starting-level reason above. B measured the gap (34 to 39 against 44 to 46) but treated it as a warning.
- **B: "dune D240 says growth isn't shown here".** True, but that rests on one loss. Without it the change is +0.5.
- **A: D240 is dune's "best covered" estimate.** True by number of tests. It is also the one closest to being contradicted.

**New: the 22 VTD overshoot is credited to the wrong thing.** `docs/SUMMARY.md:24` says "Its straight line overshot in past tests, by 22 VTD on average, or 12 without one user".

| | All users | Without user_04812 |
|---|---|---|
| Whole production method | 22.0 | 11.8 |
| of which the "never falls" step | 9.7 | 2.0 |
| of which the line after it | 12.3 | 9.8 |
| Straight-line growth on its own | 5.4 | 8.1 |

The notebook states this correctly in cell 18 and its own table shows 5.4 against 22.0. Say "The whole method overshot", or give the straight line its own number.

**Other checks**
- **Leakage:** none found. My figures use only mature values and match the table.
- **Denominators:** correct. The summary mixes total users for fjord (361) with mature counts elsewhere (350 at D7).
- **Independence:** the summary says tests reuse the same data. It doesn't say that dune's ten tests contain one miss, at D210, counted four times.
- **Favourable selection:** 3.8 and 5.1 are the two segments where slowing growth won. It lost to no growth in borealis (20.6 against 14.1) and cobalt (18.0 against 15.7). The notebook shows this; the summary should say the two were picked for that reason.
- **A limit nobody stated:** the official D180 start can't be backtested cleanly. The file holds final values only, so what was recorded for users within 13 days of a past cutoff is lost.

## 3. Requirement audit

| Requirement | Where | Evidence | Unclear or unsupported | Result |
|---|---|---|---|---|
| 1. Observed VTD and count at every horizon | Notebook section 1 | 136 of 136 match | Nothing | **Pass** |
| 2. Support: immature or sparse | Notebook section 2; summary table | 43 supported; six flagged | Why ember's 380-393 users count as history and fjord's 350 don't: the 95%-mature rule is only in `PROTOCOL.md` | **Pass; clarify** |
| 3. Are A and B useful? | Notebook section 3 | Only supported cells used | "Resembled" is weak: another segment's curve does as well. Supplied curves can't fall, so "supports continued growth" is partly built in | **Clarify** |
| 4. How each value is produced | Notebook section 4; CSV `method` and `reason` | All statuses follow their rule | Six planning estimates; growth error read as value error; 22 VTD credited wrongly | **Correct** |
| 5. Effect of extremes | Notebook section 5 | With and without one user for every supported cell | Summary leaves out dune's one-user effect (42.5 to 31.7) | **Pass; clarify** |
| 6. Uncertainty and limits | Notebook section 6; summary | Three kinds of range explained | Tolerance line mixes two kinds; "same users" wording | **Clarify** |
| Deliverable 1: reproducible notebook | `notebooks/market_c_ltv.ipynb` | Identical output in a clean copy of the repository | Fails on its own; no run instructions | **Correct** |
| Deliverable 2: concise summary | `docs/SUMMARY.md` | Two pages; second about a quarter full | Points above | **Pass; clarify** |
| Deliverable 3: AI prompts | `docs/AI_PROMPTS.md` | Prompts, checks and corrections for five phases | This review round is missing | **Correct** |

## 4. Reading it as a business user

| Question | Answer from the submission |
|---|---|
| Use directly | 37 observed values. Only 22 are within 10 VTD. Aurora from D90 and dune from D150 have ranges 28 to 49 wide. Aurora D14 and borealis D20 can't be told apart from zero |
| Depends on assumptions | The six planning estimates |
| History only | Six cells where one user sets the sign; ember D7-D60 |
| Don't use | 34 scenario ranges as plans; 46 blanks |
| What could change it | One extreme user; newer users differing from older ones; Market B-style growth |
| When to refresh | Not answered. See below |

**Refresh dates can be read off the ages,** if a new extract keeps the same users:

| Segment | Next horizon | Users now | Days until 500 | That group's average at the last supported horizon |
|---|---|---|---|---|
| borealis | D180 | 496 | 4 | -30.8 (all: -3.7) |
| dune | D240 | 477 | 5 | 38.4 (all: 42.5) |
| cobalt | D180 | 373 | 19 | 6.4 (all: -37.8) |
| aurora | D210 | 0 | 27 | 29.4 (all: 30.7) |

Allow about 13 more days for complete values. Reaching 500 doesn't make a value usable: borealis will still depend on one user, and cobalt's first group at D180 just misses the user with the 29,014 loss. That user is 160 days old, so the loss returns a day later.

**The wide ranges mostly don't help**
- 21 of the 34 scenario ranges include zero, so they don't say whether a user makes or loses money.
- The narrowest are 104 wide in borealis and 157 in cobalt. These say "unknown", which a word says better.
- They look like finished cells, and a reader may take the midpoint.
- Aurora D270 and some ember and fjord ranges carry a little more. They still rest on reference curves that Market C can't test.
- **Suggestion:** keep the ranges in the CSV. In the summary and chart, write "undetermined" with the reason.

**Wording stronger than the evidence**
- `docs/SUMMARY.md:52`: "At ±30, all 43 do" reads as expected error. It only says the stated range fits. Dune D330 passes while its own users' interval is -17 to 120.
- `docs/SUMMARY.md:22`: 3.8 against 7.2 is error in growth, not in the estimate.
- Notebook cell 26, "Rejected by our tests: production's straight line in aurora and cobalt": `experiments.md` says another common interval doesn't reject it. Use "rejected by the bias test".
- One decimal place on 32.0 (17 to 50) is false precision. "About 32" is enough.

## 5. Reproducibility

Tested in scratch copies. The project notebook was never run or changed.

| Test | Result |
|---|---|
| Three deliverables alone | **Fails in the first code cell:** `StopIteration`. It looks for `PROTOCOL.md` in a parent folder |
| `git clone`, then `uv sync --locked` | **Fails:** `FileNotFoundError: data/market_c_user_level.parquet`. `data/` is ignored by git |
| Clone plus `data/`, then `just run` | **Works** in 8 seconds. Text output identical. 51 tests pass |
| Same, with no results files, then `just run` | **Fails:** `FileNotFoundError: results/behaviour_groups.csv`. `just run` rebuilds only the recommendation |
| Four scripts below, then `just run` | **Works.** All four CSVs byte-identical, same output |
| Minimal package (13 files) | **Works,** same output |

I made the no-results copies by leaving `results/` out of the copy; nothing was deleted.

**Re-run the final notebook with saved results: 13 files**
```
notebooks/market_c_ltv.ipynb
research/recommend.py  research/common.py
results/recommendation.csv  results/e1_summary.csv  results/x1_anchored.csv  results/behaviour_groups.csv
data/market_c_user_level.parquet  data/markets_ab_reference_curves.parquet
PROTOCOL.md  pyproject.toml  uv.lock  .python-version
```
`PROTOCOL.md` is needed only to locate the folder. Add `justfile` if you want to use `just`.
```
uv sync --locked
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/market_c_ltv.ipynb
```

**Rebuild the recommendation table:** `uv run python research/recommend.py` (under 1 second; raw data only).

**Rebuild everything the notebook reads, from raw data.** Also needs `research/backtest.py`, `models.py`, `validation.py`, `agent_b.py` and `behaviour_features.py`.
```
uv sync --locked
uv run python research/backtest.py            # e1_summary.csv, 6 s
uv run python research/agent_b.py             # x1_anchored.csv, 3 s
uv run python research/behaviour_features.py  # behaviour_groups.csv, 82 s
just run                                      # recommendation.csv and notebook, 8 s
```
The three scripts don't depend on one another. No `just` recipe runs `agent_b.py` or `behaviour_features.py`.

**Reproduce all the underlying research:** not covered by one command, and I didn't test it. With no results files, `just backtest` works, but three tests then stop on missing CSVs.

**Summary length:** two pages with tables. Readable, but the heading "Assumptions and limits" is stranded at the bottom of page 1.

**Files that could confuse an evaluator**
- Four notebooks. `modeling.ipynb` and `decision_review.ipynb` carry clear "superseded" notes. Don't delete them.
- `results/reliability_map.csv`, `tolerance.csv` and `agent_b_proposals.csv` hold older classes and values with no such note.
- `note.md` (Decision review) still shows dune "D240 43.6 to D360 47.0" and 14 conditional values. A line above says it is superseded.
- `docs/AI_PROMPTS.md` shows the author's home folder path in eight prompts.
- There is no README. A short one should name the three deliverables, where to put `data/`, and the commands above.

## 6. Ten interview questions

**1. Your growth model failed your own rules. Why is it in the recommendation?**
- *Why it's fair:* the rules were frozen, then set aside after seeing results.
- *Answer:* it failed across four segments. In aurora and dune it beat no growth (3.8 against 7.2, and 5.1 against 6.8 on growth). We disclosed the choice as judgement. On review the starting level is too uncertain, so it is better shown as a scenario.
- *Unknown:* whether growth keeps slowing past D180 or D210.
- *Change first?* Yes. Move the six to scenarios.

**2. Dune's own older users average 34 to 39 at D240-D330. Why did you say 44 to 46?**
- *Why it's fair:* it looks like ignoring the only direct evidence.
- *Answer:* those averages come from 183 to 477 of the oldest users, who were already lower at D210 (32 to 38, against 42.5 for everyone). Their growth, about +2 to +3 from D270, does match. The gap is level, and one user accounts for 10.9 of the 42.5.
- *Unknown:* which group newer users will resemble.
- *Change first?* Yes. Show both numbers together.

**3. You quote an error of 3.8 for aurora. Is 32.0 accurate to about 4?**
- *Why it's fair:* the sentence reads that way.
- *Answer:* no. 3.8 is error in growth only. Against the full value it is 11.0, or 13.8 for no growth. Tests started between D50 and D120, never at D180.
- *Unknown:* the error of any start at D180.
- *Change first?* Yes. One sentence.

**4. Why publish cobalt D150 as -37.8 if you don't believe it?**
- *Why it's fair:* one user with a loss of 29,014 makes it.
- *Answer:* it is the correct average of 643 eligible users, and total value includes that loss. Without them it is 7.3. We report it and recommend nothing, because one person decides the sign.
- *Unknown:* whether the loss is genuine and how often such losses recur.
- *Change first?* No.

**5. Why not cap or trim the extremes?**
- *Why it's fair:* it is common practice and would steady every curve.
- *Answer:* users times mean gives total value; a trimmed mean doesn't. Trimming also leans one way: it adds 45 to cobalt D150 and takes 11 from dune D210. Eight of 15,338 users pass 5,000, too few to estimate a rate.
- *Unknown:* the true rate of extremes.
- *Change first?* No.

**6. Are 500 users enough?**
- *Why it's fair:* you use the threshold and also show it failing.
- *Answer:* as a count rule, yes: it is the brief's. As proof of stability, no. Six of 43 supported cells change sign without one user, and dune D210, with 643 users, has a range of 20 to 69. Only 22 of 37 values are within 10.
- *Unknown:* what error the business can accept.
- *Change first?* No.

**7. Markets A and B are mature. Why use them so little?**
- *Why it's fair:* the brief asks about them, and ember and fjord have nothing else.
- *Answer:* they disagree: aurora at D180 is 13 in A and 85 in B, against 31 in C. Market A's growth predicted well (3.75), but the wrong segment's curve did better (2.65). So the test rewards any modest growth, not segment knowledge.
- *Unknown:* which market C will follow. If B, aurora D210 is 57.
- *Change first?* Yes, lightly. Add the wrong-segment result.

**8. Are newer users worth less than older ones?**
- *Why it's fair:* it decides whether any of this applies to future acquisitions.
- *Answer:* possibly. Weighting newer users equally at early ages gives aurora 20.3 at D120, not 31.9. That gap is clear of zero (3 to 22). At D180 (25.1 against 30.7) it isn't.
- *Unknown:* age, arrival date and calendar effects can't be separated here.
- *Change first?* Yes. Fix the "same users" wording.

**9. What can I do with a range of -190 to 75?**
- *Why it's fair:* it can't change a decision.
- *Answer:* nothing, except know not to plan on borealis D210. It spans what Market C's own users and the cases allow. Twenty-one of 34 scenario ranges include zero.
- *Unknown:* even the sign.
- *Change first?* Yes. Say "undetermined" in the summary and leave the range in the CSV.

**10. What would you do next week, with no new model?**
- *Why it's fair:* it tests whether the work leads to action.
- *Answer:* refresh. Borealis reaches 500 users at D180 in about 4 days, dune at D240 in 5, cobalt at D180 in 19, aurora at D210 in 27. Check the eight extreme accounts, five of them in borealis and cobalt. Ask why values stop about 13 days early.
- *Unknown:* whether the extract is refreshed daily.
- *Change first?* Yes. Put the dates in the summary.

## 7. Issues by severity

| Severity | Issue | Where |
|---|---|---|
| **Submission blocker** | Three files alone don't run; a clone lacks `data/`; no instructions | Notebook cell 1; `.gitignore:6` |
| **Submission blocker** | AI record doesn't cover this round | `docs/AI_PROMPTS.md`, end |
| **Material** | Six planning estimates rest on starts that other readings put lower | `research/recommend.py:84-88`; `docs/SUMMARY.md:3,9,12` |
| **Material** | Dune's one-user effect and older users' averages missing from the summary | `docs/SUMMARY.md:12,40` |
| **Material** | Growth error presented as estimate error | `docs/SUMMARY.md:22`; notebook cell 18 |
| **Material** | 22 VTD credited to the straight line | `docs/SUMMARY.md:24` |
| **Material** | Planning and scenario ranges follow different rules, and the test skips planning | `research/recommend.py:70-75,85-86`; `tests/test_recommendation.py:60-62` |
| Communication | Growth rate used isn't the one tested | `research/recommend.py:44`; `research/models.py:37-38` |
| Communication | "Following the same users" | `docs/SUMMARY.md:38`; notebook cells 24-26 |
| Communication | Tolerance line mixes two kinds of range | `docs/SUMMARY.md:52` |
| Communication | Refresh question asked, not answered | `docs/SUMMARY.md:55` |
| Communication | Ember and fjord treated differently without the reason | `docs/SUMMARY.md:13-14` |
| Communication | "Rejected by our tests" for the straight line | Notebook cell 26 |
| Communication | Criterion 6 unmet, with no exception there | `OBJECTIVE.md:40` |
| Optional | `just` recipe that rebuilds the notebook's inputs | `justfile:28-30` |
| Optional | "Undetermined" in place of very wide ranges | Notebook cell 2; `docs/SUMMARY.md` |
| Optional | Home folder path in prompts; stranded heading; superseded notes on old CSVs | As above |

## 8. Not checked

- Whether the prompt record is complete or verbatim.
- B's removal of every single user in aurora, B's weights for combining Market A with slowing growth, and A's error correlations.
- The bias test behind "rejected", the frozen adoption result, the other behavioural claims, and the estimator study.
- Every research script from raw data. I rebuilt only what the notebook reads.
- Another operating system, or a machine without a warm `uv` cache.
- Whether extremes are genuine, why values stop 13 days early, and whether older users represent newer ones. The supplied data can't answer these.
