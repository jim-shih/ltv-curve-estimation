# Mechanism report B: user trajectories and extreme values

Descriptive, on data already seen; no forecasting candidate was run. Code: `research/mechanism_b.py` (seeded, about 3 seconds). Tables: `results/mechanism_b_*.csv`.

**Settled** means `days_observed >= h + 13`; **official** means `>= h`. Intervals are 90% user bootstraps, probably too narrow. Shares use 90% Wilson intervals, since a bootstrap has zero width at a zero count. None is corrected for multiple looks.

## Answer

1. **Extreme users are mixed, not one type.** Of the eight beyond 5,000, some build up, some swing both ways and two jump from ordinary values. The data can't name a cause.
2. **Three were extreme by D30; five became so later.** Three of the five already stood out at D30. The other two (Cases 4 and 7) looked like 100 to 400 other users, and either can flip a cell's sign.
3. **Slowing is established in how often values change, not in how much.** Net growth slows in aurora, and less consistently in dune. It isn't established in borealis or pooled, and cobalt is mixed.
4. **Fewer changes don't translate one for one into slower growth,** because losses become rarer too.
5. **No preprocessing choice keeps the total value except the raw mean.** No recommendation changes.

## 1. What a net change, ΔV = V(t2) − V(t1), shows

| Variable | Shows | Doesn't show |
|---|---|---|
| Zero change | The two recorded values are equal | That nothing happened: offsetting events look the same |
| Gain or loss | Direction of the net difference | Number, size or order of events |
| Absolute movement | A lower bound on the total movement | Event count or volume |
| Sign reversal, or a persistent level | The total crossed zero, or barely moved | A cause |
| Concentrated jump | Most movement fell between two horizons | One event rather than many |

**Several histories give one path.** A user at 10 on D7 and D14 could have had no events, a +50 and a −50, or one not yet recorded. A +3,760 interval could be one event, forty, or one late posting. Deposits, bets, settlements and churn are latent possibilities only.

## 2. The twelve cases (`cases.csv`, `influence.csv`, `trajectories.csv`)

Eight users pass 5,000 while eligible (confirmed). Eleven are the most influential in the 43 supported cells; seven are in both groups. Percentiles compare absolute values with same-segment users at D30.

| Case | Segment, age | D7 → D30 → last value | Passes 5,000 | D30 percentile: level / movement | Largest interval change | Share of movement in one interval |
|---|---|---|---|---|---|---|
| 1 | aurora, 134 | 955 → 6,626 → 19,519 | D30 | 99.98 / 99.96 | +12,599, D40-50 | 42% |
| 2 | aurora, 155 | 854 → 5,366 → 11,475 | D30 | 99.96 / 99.98 | +6,253, D20-30 | 28% |
| 3 | borealis, 230 | 82 → −979 → 126 | D20 | 99.83 / 99.98 | −6,994, D14-20 | 32% |
| 4 | borealis, 234 | 7 → 25 → −28,118 | D60 | 90.1 / 90.5 | −27,698, D50-60 | 98% |
| 5 | borealis, 248 | 610 → 3,132 → 11,052 | D60 | 99.98 / 99.95 | +3,134, D120-150 | 30% |
| 6 | cobalt, 160 | 846 → 2,252 → −29,014 | D120 | 99.93 / 99.93 | −19,622, D120-150 | 54% |
| 7 | cobalt, 204 | 11 → 53 → −7,954 | D120 | 92.6 / 92.5 | −9,384, D90-120 | 87% |
| 8 | dune, 376 | 2,993 → 2,993 → 7,011 | D210 | 99.89 / 0 | +3,760, D180-210 | 94% |
| 9 | aurora, 163 | −2,600 → −2,286 → −1,457 | never | 99.92 / 99.90 | −875, D7-14 | 30% |
| 10 | aurora, 190 | 422 → 840 → 2,962 | never | 99.78 / 99.57 | +938, D60-90 | 37% |
| 11 | borealis, 142 | −1,307 → −1,250 → −1,174 | never | 99.88 / 97.1 | +55, D14-20 | 35% |
| 12 | cobalt, 163 | 1,517 → 2,069 → 1,329 | never | 99.86 / 99.72 | −840, D120-150 | 50% |

- **Persistence.** Once past 5,000, seven of eight stay past it at every later eligible horizon. Case 3 was past it at one horizon only and ended near zero.
- **Case 6's last change isn't settled:** −29,014 is recorded to about day 147.

**Effect on the official curves**

| Case | Cell | Mean | Mean without | Growth from D30 to the last supported horizon the case reached | Without |
|---|---|---|---|---|---|
| 1 | aurora D120 | 31.9 | 22.2 | 24.8 | 16.4 |
| 2 | aurora D150 | 27.4 | 19.5 | 20.3 | 13.4 |
| 4 | borealis D150 | −3.7 | 22.4 | −8.2 | 17.9 |
| 5 | borealis D150 | −3.7 | −12.9 | −8.2 | −16.6 |
| 6 | cobalt D150 | −37.8 | 7.3 | −49.1 | −2.5 |
| 7 | cobalt D120 | −6.0 | 4.7 | −49.1 | −36.8 |
| 8 | dune D210 | 42.5 | 31.7 | 21.5 | 14.0 |

**Established:** one user decides the sign in borealis (D60-D150) and cobalt (D120-D150). Aurora's D120 peak owes 9.7 to Case 1, who hasn't reached D150.

## 3. Could they have been detected? (`detection.csv`)

Looking back, every case is obvious. The fair test is how many *other* same-segment users looked at least as extreme at the cutoff. Each threshold is the case's own value, which flatters detection.

| Case, crossing later than D30 | Others at least as high in level, D30 | In movement, D30 | Level, last horizon before crossing |
|---|---|---|---|
| 5 | 0 of 4,197 | 0 | 0 of 3,385 (D50) |
| 6 | 0 of 1,433 | 0 | 0 of 1,026 (D90) |
| 8 | 0 of 890 | all 890 | 0 of 699 (D180) |
| 4 | **412 of 4,197** | 398 | 284 of 3,385 (D50) |
| 7 | **105 of 1,433** | 107 | 105 of 1,026 (D90) |

- One level rule loose enough to catch all five flags 1,328 of 11,580 users: 1,323 false alarms so far, or 0.4% hits.
- **Size was visible for three; direction wasn't.** Case 6 stood at +2,252 and then lost 31,000. Case 5 looked similar and gained 8,000.

## 4. Hypotheses for extreme values

| Hypothesis | Would imply | Evidence | Status |
|---|---|---|---|
| H1 persistent high value | Steady one-way build-up | Case 5: 10 gains, no loss. Case 10 the same. Case 1: 5 gains, 1 loss | Fits some cases |
| H2 rare large jumps | Ordinary path, then one interval dominates | Cases 4 (98%) and 7 (87%) | Fits two |
| H3 frequent large swings | Large changes in both directions | Cases 2, 3 and 6. Of 20 users with a change of 1,000 or more by D120, 6 had several, and 4 of those 6 had both directions | Fits some cases |
| H4 high start, little after | High D7, few changes | Case 11; Case 8 until D180, when it gained 3,760 | Fits; doesn't guarantee later calm |
| H5 recording or settlement effect | Jumps share a date, or reverse | Jumps fall 10 to 216 days before the snapshot, with no common window. Case 4 hadn't reversed by D210. Case 8's flat-jump-flat path would fit a late posting | Shared date not supported; individual delays **not identifiable** |
| H6 data error | Duplicates, isolated outliers | None found earlier (ws1 F5); Cases 4 and 7 are the least reassuring | **Not identifiable** |
| H7 one random process, scale varies by user | Large changes repeat in the same users, signs unpredictable | 30% (16 to 48) of those with one large change had another, against 0.3% if all users shared the same rates. Next large change had the opposite sign in 8 of 19 pairs (26% to 61%); independent signs give 50% | **Supported** as a description; doesn't exclude H1-H3 |

H7 covers most cases, but not Cases 4 and 7, whose earlier movement was under 50. With 19 pairs, moderate sign persistence would be missed.

## 5. Are the cases isolated? (`patterns.csv`)

4,875 users in the four main segments, settled at D120. "Early high" is the top 1% of absolute D30 value in the segment (225 to 760 VTD). The sensitivity uses the top 5% (60 to 136).

| Pattern | Top 1% | Top 5% |
|---|---|---|
| Early ordinary, later beyond 1,000 | 13 of 4,814 = 0.27% (0.17 to 0.42) | 7 of 4,576 = 0.15% |
| Early ordinary, later beyond 5,000 | 2 of 4,814 = 0.04% | 2 of 4,576 |
| Early high, first beyond 1,000 after D30 | 11 of 44 = 25% (16 to 37) | 17 of 282 = 6% (4 to 9) |
| Early high, stays (same sign, at least half) | 53 of 61 = 87% (78 to 92) | 249 of 299 = 83% |
| Early high, reverses sign | 5 of 61 = 8% (4 to 16) | 35 of 299 = 12% (9 to 15) |
| High D7 value, no change by D30 | 18 of 67 = 27% (19 to 37) | 87 of 289 = 30% |
| Of those, later moved 1,000 or more | 0 of 18 (up to 13%) | 0 of 87 (up to 3%) |
| One interval holds 80% of later movement, among users with two or more later changes | 125 of 909 = 14% (12 to 16) | 90% cut: 76 of 909 = 8% |

- **Recurring:** early high values usually stay; about 1 in 10 reverses.
- **Rare:** ordinary users who later become extreme.
- **Isolated:** Case 8. No quiet, high-start user moved 1,000 by D120, Case 8 included; its gain came after D180.
- None of the 3,111 users with no change by D30 had a change of 1,000 or more by D120. Case 8 did later, so they can't be excluded.

## 6. Growth decomposition (`decomposition.csv`)

E[ΔV] = p₊m₊ − p₋m₋ is an identity. It holds in all rows, each using the same users at both ends. Selected windows, settled:

| Segment, window | n | p₊ | p₋ | p₀ | m₊ | m₋ | Net (90%) | Per day | Changes ≥1,000: count, net | Net from the rest |
|---|---|---|---|---|---|---|---|---|---|---|
| aurora D90-120 | 1,635 | 12.6% | 3.0% | 84.4% | 45 | 100 | 2.6 (0.1 to 5.1) | 0.09 | 1, −0.7 | 3.4 |
| aurora D120-150 | 1,170 | 11.7% | 2.9% | 85.4% | 40 | 92 | 2.0 (0.0 to 4.1) | 0.07 | 0 | 2.0 |
| borealis D50-60 | 2,777 | 8.7% | 3.6% | 87.6% | 32 | 327 | −9.1 (−29.2 to 1.8) | −0.91 | 3, −9.2 | 0.1 |
| cobalt D90-120 | 808 | 14.4% | 5.1% | 80.6% | 33 | 438 | −17.4 (−42.5 to 2.3) | −0.58 | 2, −19.0 | 1.6 |
| dune D180-210 | 553 | 6.5% | 2.4% | 91.1% | 144 | 34 | 8.6 (0.1 to 22.2) | 0.29 | 1, 6.8 | 1.8 |

- Gains are about three times as common as losses; losses are often larger.
- Changes of 1,000 or more involve 0 to 4 users per segment and interval, yet hold 12% to 51% of pooled movement up to D210.
- **Official against settled:** cobalt D120-150 is −29.0 (n = 643) officially and +2.8 (n = 491) settled. Case 6 is the difference.

## 7. Is growth slowing? (`windows.csv`, `slowing.csv`)

Equal 30-day windows and a fixed cohort rule out window length and changing users. Cohort settled at D150. Change from D30-60 to D120-150:

| | aurora (1,170) | borealis (542) | cobalt (491) | dune (737) | Pooled (2,940) |
|---|---|---|---|---|---|
| Share changing, first → last | 23.6% → 14.6% | 21.6% → 13.1% | 25.3% → 16.7% | 18.6% → 12.1% | 22.2% → 14.0% |
| Change in net growth | **−4.3 (−7.2 to −1.3)** | **+60.6 (1.1 to 156.5)** | −2.7 (−9.2 to 4.0) | **−4.4 (−7.9 to −1.6)** | +7.9 (−3.6 to 26.5) |
| from fewer gains, p₊ | **−2.8** | **−5.2** | **−4.6** | **−2.3** | **−3.6 (−4.9 to −2.5)** |
| from gain size, m₊ | −0.6 | **+7.1** | +3.7 | −0.9 | +1.6 (−0.4 to 4.0) |
| from loss frequency, p₋ | **+1.5** | **+16.9** | +0.1 | −0.5 | **+1.9 (0.4 to 4.3)** |
| from loss size, m₋ | **−2.3** | +41.8 | −1.9 | −0.7 | +8.0 (−1.5 to 24.8) |

Bold excludes zero. The split is exact: each factor's change times the average of the other factor.

- **Frequency: established.** The share changing falls in every segment and in all three cohorts (settled at D120, D150, D180). Pooled falls are 6.3, 8.2 and 8.2 points.
- **Size: not established.** Pooled, for changes under 1,000, mean gain size moves by +0.1 (−7.7 to 8.8) on a base of 37, so a fall or rise of about a quarter can't be excluded. The typical (log) size *rises*, by 0.45 (0.26 to 0.63). The users still changing may simply be the larger ones. The exception is aurora, whose losses got larger (−2.3, −3.7 to −1.0); in the D180 cohort (n = 106) that is unclear.
- **Net growth.** Aurora slows in all three cohorts. Dune slows in two; the D180 cohort is undecided (−2.5, −6.3 to 0.4). Cobalt slows only in the D180 cohort (−4.2, −8.6 to −0.5; n = 265). Borealis seems to speed up because Case 4's loss sits in the first window.
- **After D60 the case is weaker.** From D60-90 to D120-150, aurora's net growth changes by +0.6 (−2.7 to 4.0) and the pooled figure by −0.2 (−2.7 to 2.5), while frequency still falls 3.2 points (2.1 to 4.2). Dune is −3.2 (−5.2 to −1.4) here, but −1.0 (−3.2 to 1.1) to D150-180.

**Which explanation?**

| Explanation | Finding |
|---|---|
| Fewer users changing | Yes, all segments |
| Smaller changes | Not shown |
| More cancellation | Yes in aurora and dune (net ÷ gross falls 0.36 and 0.75). Not shown pooled |
| Changing population | Ruled out here by the fixed cohort, but it matters: aurora D60-90 is +1.4 in this cohort and +5.6 among all who reached D90 |
| Recording lag | Not the cause: settled users show the fall |

## 8. Preprocessing (`preprocessing.csv`)

The business question is total value: users × mean. Official users.

| Method | aurora D120 | borealis D150 | cobalt D150 | dune D210 | What it estimates |
|---|---|---|---|---|---|
| **Raw mean** | **31.9** | **−3.7** | **−37.8** | **42.5** | Value per user |
| Delete top user | 22.2 | 22.4 | 7.3 | 31.7 | Mean of everyone else |
| Winsorise 0.5% a side | 15.0 | 11.4 | 14.7 | 40.3 | Mean with limited tails |
| Trim 0.5% a side | 11.9 | 12.2 | 10.8 | 27.3 | Mean of the middle 99% |
| Median | 4.7 | 4.6 | 4.7 | 4.7 | The middle user |
| Signed log, converted back | 3.6 | 3.6 | 2.9 | 5.0 | A typical size |
| Only users who changed since D7 | 66.4 | −15.9 | −89.8 | 98.6 | Mean of changers |
| Running maximum of means | 31.9 | 4.5 | 14.1 | 42.5 | Best mean so far |
| Separate tails, recombined | 31.9 | −3.7 | −37.8 | 42.5 | The raw mean again |
| Upper tail only | 33.2 | 26.8 | 19.6 | 48.2 | Mean with large losses ignored |
| **True total** | **64,319** | **−4,028** | **−24,337** | **27,358** | |
| Total implied by winsorising | 30,233 | 12,293 | 9,471 | 25,916 | |

- Winsorising takes 53% off aurora and turns cobalt from a loss into a gain.
- **The median can't rank segments:** it is about 4.7 everywhere.
- **Monotonicity fits none of these mechanisms.** It ignores recorded losses and adds 33,000 to cobalt D150.
- **Separate tails** return the raw mean. As a model they need tail rates, which 0 to 2 users per segment and direction can't give.
- **Justified:** the raw mean, with one-user-removed and winsorised values as sensitivities.

## 9. Main findings in nine steps

| Step | A: extreme users decide the mean | B: growth slowing |
|---|---|---|
| Observation | Removing one user flips six cells | Share changing 22.2% → 14.0% |
| Possible process | Scale differs by user; signed jumps | Fewer users changing, or the same users less often |
| Competing | Fixed types, recording delay, error | Window length, changing users, lag, smaller changes |
| Implication | Large changes recur; signs vary | Fall persists in a fixed, settled cohort |
| Evidence | 30% recur; 8 of 19 signs switch; two from ordinary starts | It does, in frequency; size undecided |
| Unidentified | Cause; whether errors exist | Who stopped and why; size trend |
| Preprocessing | Keep all; show sensitivities | Equal windows, settled users |
| Modelling | Don't forecast tail rate or direction | A straight line assumes size rises as frequency falls. That isn't shown. Nor is zero growth |
| Recommendation | Keep the six sign-fragile cells as history only | Keep slowing growth as a scenario, not a forecast |

## What would change a recommendation

- **Nothing here does.** The 37 observed values stand. The findings support history-only status for the six sign-fragile cells and scenarios beyond support.
- **This would:** transaction records showing that Case 4, 6, 7 or 8 is an error. Removing Case 4, 6 or 8 would move borealis D150 to 22.4, cobalt D150 to 7.3 or dune D210 to 31.7.

## What stays unidentified

The cause of any jump; whether an interval holds one event or many; whether extreme users are fixed types or draws from one process; the size trend; tail rates by segment beyond 5,000.

## Strongest argument against these conclusions

- **The hypothesis table rests on eight users chosen because they are extreme.** Almost any process would look mixed in so few. The recurrence result (6 of 20) is the main group-level support.
- **Aurora's slowing is mostly a high first window.** After D60 its net growth is flat, so "an early burst, then steady growth" fits as well.
- **The cohorts overlap,** so they aren't three confirmations, and they describe older users only.
