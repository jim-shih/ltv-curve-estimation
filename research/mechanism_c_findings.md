# Mechanism report C: from process to model

> **Lead's correction.** The scorecard's "q: not predictable, AUC 0.50" tested early *net change* only. With the number of early changes, AUC is 0.61 (0.58 to 0.63): frequent changers gain less often. Read it as "weakly predictable".

Description, algebra and power only; no candidate was scored. Code: `research/mechanism_c.py` (9 seconds, seeded, identical on two runs). Tables: `results/mechanism_c_*.csv`.

**Settled**: `days_observed >= h + 13`. **Official**: `>= h`. Intervals are 90% user bootstraps, probably too narrow. Nothing is corrected for multiple looks unless stated.

## Answer

1. **Log growth is compatible with aurora and dune, but not identified.** The share of users changing falls more slowly than log needs. Log also needs net value per changing user to halve. Aurora shows 0.52 of its starting value, but the interval is 0.01 to 1.17.
2. **Aurora's curve mixes growth with a change in who is counted.** A log fitted to the published curve rises 34% faster than one fitted to same-user steps (10.5 against 7.8 per log-day).
3. **Only change frequency is well measured, predictable and similar across segments.** It carries almost none of the uncertainty in value.
4. **A common fall in frequency is supported. Common growth in value can't be confirmed or excluded.**
5. **No new experiment is justified, and no recommendation changes.**

## 1. The process and what can be seen

Concept: ΔVᵢ = Σⱼ Yᵢⱼ over Nᵢ events. Supplied: only Vᵢ at 17 horizons.

- One event of 10, and three events of 50, −50 and 10, give the same record. So **N and Y are not identifiable**, and P(ΔV ≠ 0) is not the event rate.
- Estimable: ΔV between supplied horizons, for users who reached both. That gives p, q, m₊ and m₋.

**Why separate components don't improve the mean.** With a gains and b losses among n users:

p̂(q̂m̂₊ − (1−q̂)m̂₋) = (a+b)/n × [Σgains − Σlosses]/(a+b) = ΣΔV/n

The counts cancel, so this is the sample mean, with its variance. Only outside information on a component changes it. Giving weight B to a common value has error (1−B)²·SE² + B²·gap². Full pooling helps, roughly, only if a segment's true gap from the common value is below its own standard error. For D30-D120 growth that error is 3.4 (dune), 9.3 (aurora), 17.7 (borealis) and 19.0 (cobalt).

## 2. Is log growth supported? (`log_components.csv`, `shape_requirements.csv`)

For growth k·ln(h), a window's mean change is k·ln(b/a). Fixed settled cohorts, relative to D30-D60:

| | D60-90 | D90-120 | D120-150 |
|---|---|---|---|
| *Log needs* | 0.58 | 0.42 | 0.32 |
| *Square root needs* | 0.77 | 0.65 | 0.57 |
| *Linear needs* | 1 | 1 | 1 |
| **Aurora, n = 1,170**: net | 0.23 (−0.13 to 0.61) | 0.35 (−0.15 to 0.84) | 0.32 (0.00 to 0.72) |
| share changing | 0.73 | 0.67 | 0.62 (0.56 to 0.68) |
| mean gain | 0.87 | 0.97 | 0.91 (0.63 to 1.29) |
| mean loss | 2.08 | 3.14 | 2.69 (1.61 to 4.68) |
| **Dune, n = 737**: net | 0.71 (0.42 to 1.58) | 0.22 (−0.27 to 1.00) | −0.04 (−0.91 to 0.28) |
| share changing | 0.70 | 0.70 | 0.65 (0.55 to 0.75) |
| mean gain | 1.10 | 0.74 | 0.76 (0.43 to 1.39) |

**What each shape needs from net value per changing user at D120-D150**, given the observed share changing:

| | Log | Square root | Linear | Seen |
|---|---|---|---|---|
| Aurora | 0.52 | 0.92 | 1.61 | 0.52 (0.01 to 1.17) |
| Dune | 0.50 | 0.88 | 1.54 | −0.07 (−1.43 to 0.44) |

- **Frequency alone gives roughly square-root growth, not log.** This agrees with the fitted activity decay of 0.50 (0.46 to 0.56) in `activity_beta.csv`. E1 adopted neither.
- **Aurora matches log because losses grew, not because gains shrank.** Mean loss rose from 34 to 92. Had it stayed at 34, the last window would be 0.59 of the first, close to a square root.
- **Linear needs each remaining changer to be worth 1.6 times more.** Aurora would need a mean gain of 77; it shows 40.
- **Dune's later windows break the pattern.** In its D210 cohort (n = 553), the last window is 3.07 times the first, mostly one user.

**Fit to the whole path** (`shape_fit.csv`; p-value for misfit, bootstrap covariance):

| Cohort | Flat | Log | Square root | Linear | Free to D60, then steady | Free to D60, then flat |
|---|---|---|---|---|---|---|
| Aurora to D150, from D30 | 0.000 | 0.49 | 0.14 | **0.024** | 0.90 | 0.030 |
| same, from D7 | 0.001 | **0.022** | 0.20 | 0.025 | 0.90 | 0.024 |
| Dune to D150, from D30 | 0.12 | 0.16 | 0.08 | 0.07 | **0.036** | 0.08 |

- Aurora still grew from D60 to D150: 5.7 (2.3 to 9.4).
- **Power is low** (`shape_power.csv`). If steady growth after D60 were true in aurora, log from D30 would be rejected 15% of the time (74% from D7). In dune, from D30, no comparison exceeds 14%.

**How far apart are the shapes later?** (`shape_separation.csv`) Growth beyond today's last supported level, each shape matched to past official same-user growth. Not forecasts.

| | Log | Early burst, then steady | Gap | Settled users needed to see the gap |
|---|---|---|---|---|
| Aurora D240 | 2.0 | 5.9 | 3.9 | 900 to 13,900 |
| Aurora D270 | 2.8 | 8.8 | 6.0 | 700 to 24,200 |
| Dune D240 | 0.9 | 2.7 | 1.7 | 1,700 to 54,700 |

80% power, one-sided 5%, paired changes. The range depends on whether the largest winners are included. Log against no growth in aurora at D240 needs at least 3,300.

**So waiting for 500 users at D240 won't settle the shape.** Both shapes sit inside aurora's current D240 cases (30.7 to 43.0), and the D180 level itself is only known to 17.1-44.6.

## 3. Component scorecard (`components.csv`)

| | p: changes | q: gain, if changed | m₊: gain size | m₋: loss size |
|---|---|---|---|---|
| Relative standard error, D90-120, by segment | 6-9% | 3-6% | 19-32% | 30-60% |
| Predictable at D30 | **Yes**: AUC 0.83 (0.81 to 0.84) | **No**: 0.50 (0.46 to 0.53) | **Yes**: rank correlation 0.59 | Partly: 0.30 |
| Newer ÷ older arrivals, D30-60 | 0.64 aurora, 0.67 borealis, 0.80 cobalt, 1.63 dune (n = 68) | 0.89 to 1.09 | 0.29 aurora (0.16 to 0.62); rest undecided | 0.19 to 1.12 |
| Highest ÷ lowest segment, D30-120 | 1.2 | 1.1 | 2.5 | 9.4 |
| Last ÷ first window, same users | 0.63 (0.59 to 0.67) | 0.93 (0.88 to 0.99) | 1.27 (0.92 to 1.66) | 0.31 (0.13 to 1.61) |
| Held by the top 5 users, D30-120 | none | none | 40-62% | 43-84% |
| **Verdict** | Estimable and predictable, but **not stable across arrivals** | Estimable, not predictable | Rank predictable, mean not | **Too weak to extrapolate** |

Early movement explains 5% (0.2% to 35%) of the variance in later net change.

## 4. Growth or a change in who is counted? (`composition.csv`)

For eligible sets A(t₂) ⊂ A(t), exactly:

mean(t₂) − mean(t) = [mean of V(t) in A(t₂) − mean of V(t) in A(t)] + mean of V(t₂) − V(t) in A(t₂)
 = **who is counted** + **same-user change**

| Curve | Change | Same-user | Who is counted | Settled: same-user / who |
|---|---|---|---|---|
| aurora D7-D180 | 28.2 | 22.5 (6.0 to 38.8) | 5.6 (−8.9 to 19.8) | 22.5 / −6.9 (to D150) |
| — D60-D120 only | 16.4 | 7.0 | **9.4** | 8.3 / 13.7 |
| — D120-D150 only | −4.5 | 2.8 | −7.3 | 2.0 / −22.2 |
| borealis D7-D150 | −5.7 | 5.6 (−14.2 to 21.5) | −11.3 (−45.0 to 11.4) | 6.0 / −36.8 |
| cobalt D7-D150 | −43.0 | −40.6 (−119 to 10) | −2.4 (−14.2 to 8.5) | −12.5 / 0.3 (to D120) |
| dune D7-D210 | 28.4 | 24.1 (12.0 to 39.3) | 4.3 (−1.4 to 10.1) | 24.9 / 3.2 |
| ember D7-D120* | −4.4 | 2.5 (−6.3 to 10.6) | **−6.9 (−14.2 to −0.4)** | 1.7 / −1.1 |
| fjord D7-D60* | 30.2 | 28.1 (4.4 to 67.2) | 2.1 (−5.3 to 9.1) | 12.5 / 2.9 |

*Under 500 users. Grove and harbor have under 100. Every step is in the CSV.

- **Aurora's rise and dip around D120 is mostly composition.** Same-user change is positive in every step after D14. The dip's composition part is uncertain (−27.4 to 6.5).
- **Fitted growth depends on which curve is used** (`fitted_growth.csv`):

| Log slope from D7 | Published curve | Same-user steps | Difference |
|---|---|---|---|
| aurora | 10.5 | 7.8 | 2.7 (0.3 to 5.3) |
| dune | 7.2 | 5.8 | 1.5 (0.1 to 2.9) |

Borealis and cobalt are undecided. A straight line shows the same bias (aurora 5.6 against 4.2 per 30 days), and the production rule fits the published curve. The slowing case in `recommend.py` already uses same-user steps.

**Worked example, no noise** (`worked_example.csv`; one arrival a day, up to 240 days):

| Case | True slope for the newest user | Fitted to published curve | Fitted to same-user steps |
|---|---|---|---|
| Nobody grows; older users start up to 10 higher | 0 | **1.3** | 0 |
| Everyone grows at 5; values stop 13 days early | 5 | 5.0 | **4.8** |
| Older users grow up to twice as fast | 5 | 9.6 | **8.2** |

- **The lag** trims same-user steps. In the last supported 30-day step, unrecorded days are 19% of the total in aurora, 11% in borealis, 5% in cobalt and 3% in dune.
- **New customers.** Their LTV needs their own start plus their own growth. Same-user steps remove differences in start, not in growth (last row). Aurora's newer arrivals already change 36% less often at D30-D60. One snapshot can't separate age, arrival and calendar date: arrival + age = date.

## 5. Models and what they assume

Estimand for all: mean same-user change beyond the last supported horizon, unless stated.

| Model | Implied mean change, a to b | Supports it | Contradicts it | Not identified | Bias / variance | Data needed | Defensible here? | Could change |
|---|---|---|---|---|---|---|---|---|
| No growth | 0 | Lowest loss in E1 | Aurora +5.7 after D60; E1 bias −6.2 | Whether growth stops later | Low if rising / lowest | Level only | Low case | Scenario floor |
| Linear | c(b−a) | Dune from D30 | Aurora p = 0.02; needs value per changer ×1.6 | Dune's shape | High if slowing / high | Long fixed cohort | High case only | Scenario top |
| Log | k·ln(b/a) | Aurora from D30 | Aurora from D7; frequency falls too slowly | Size and sign balance | Either way / moderate | 900+ settled at D240 | Middle case, not a forecast | Scenario middle |
| Production | Line through running maximum | None direct | Recorded falls; composition; E1 error +22 | Smoothing step | High / high | Official curve | **No** | None |
| Paired increments | Sum of same-user steps | Removes starting gaps | Activity differs by arrival | Newer users' growth | Less start bias, lag trims it / lower | Users at both ends | As a check; no growth past data | Wording |
| Anchored A/B | Market C level + reference change | Market A near in X1 | A and B disagree; curves can't fall | Shared users or causes | Unknown / hides noise | A/B users and tails | Named case only | Scenario range |
| Behavioural strata | Σ wₖ × group mean | Predicts p | η² at most 1.2%; own shares return the mean | Newer users' value by group | Moves by new weights / small cut | Stable group means | No gain | None |
| Signed hurdle | p(q·m₊ − (1−q)m₋) | The identity | q unpredictable; m₋ error 30-60% | Future m₋ | None as identity / unchanged | Hundreds of large changes | Description only | None |
| Frequency-severity | E[N]·E[Y] | None | N and Y unseen | N and Y | Undefined | Transactions | **No** | None |
| Rare jumps | Body + λ₊J₊ − λ₋J₋ | Two ordinary users jumped | 0-2 users per side past 5,000 | λ and J by segment | Prior-driven / huge | Many more extremes | Stress case only | Sign-fragile cells |
| Partial pooling | Shrink toward common growth | Frequency fall shared | Raw growth p = 0.09, undecided | Size of true gaps | Moves losses between segments / lower | More segments | Not yet | Borealis, cobalt |

## 6. Do segments need different models? (`common_growth.csv`, `body_growth.csv`)

| Quantity | Same in four segments? | Smallest single-segment gap found 80% of the time |
|---|---|---|
| Fall in share changing, D30-60 to D120-150 | **Supported**: 34-39% in each, p = 0.88 | 23-29% of the remaining share |
| Raw growth, D30-D120 | **Can't tell**: p = 0.09 (0.03 by shuffling) | 27 to 64 VTD, against 8 for common growth |
| Growth clipped at ±100, D30-D120 | Not rejected: p = 0.21 | 2.4 to 3.6 |
| Same, D30-D150 | **Rejected**: aurora 5.4, others 1.4 to 2.1, p = 0.003 | 3.2 to 4.8 |
| Same, users seen up to 200 days | Not rejected: p = 0.31 (dune n = 75) | Not computed |

| Segment | Verdict | Why |
|---|---|---|
| aurora | Common mechanism, different level, is possible. Growth stays a scenario | Best data, but shape not identified |
| dune | Same. The level differs from D7 | Case 8 makes most of D180-D210 |
| borealis | Explicit tail-risk scenario | One user sets the sign |
| cobalt | Explicit tail-risk scenario | One user sets the sign; loss-size error 59% |
| ember | No defensible extrapolation; keep A/B as scenarios | 190 users at D120 |
| fjord | No defensible extrapolation | 195 users at D60; one carries much of the growth |
| grove, harbor | No defensible extrapolation | 71 and 19 users |

- **Different user mixtures:** supported for activity only (report A).
- **Segment-specific growth:** one hint (aurora to D150), gone once arrival period is matched.

## 7. Claims of A and B, checked (`claims.csv`)

| Claim | Holds? | My numbers |
|---|---|---|
| A: the segment label explains 0.13% of D120 variation | **Number yes, reading no** | Shuffled labels give 0.06% (0.01 to 0.15). With heavy tails this is small whatever the truth |
| A: aurora grows like B, dune like A | **Aurora no; dune yes** | Aurora to D120 is 23.4, or 15.5 without one user (A 7.0, B 30.0). To D150 it is 12.1 (A 8.8, B 55.0); to D180, 13.3 (A 9.2, B 73.5). **Drop A's third qualification** |
| A: dune's extra idleness disappears at matched arrival | **Not established** | Gap 0.4 points (−6.7 to 7.5), n = 143. The original 6.3 is inside |
| B: share changing falls in every segment | **Yes** | −6.5 to −9.0 points; all intervals exclude zero |
| B: aurora's net growth slows | **Yes, from a high first window** | −4.3; −3.4 (−5.3 to −1.5) without five users. D120 cohort without three: −2.0 (−4.6 to 0.6) |
| B: losses become rarer too | **Aurora yes, dune no** | Aurora losses ×0.56. Dune ×1.40 (0.96 to 2.11). Pooled gain share *falls* 5.4 points (0.9 to 9.8) |
| B: typical size rises, perhaps by selection | **It is selection** | Users changing in both windows: −0.06 (−0.25 to 0.13). They began 4.4 times larger than those who stopped |

## 8. Main findings in nine steps

| Step | Log growth | Composition |
|---|---|---|
| Observation | Net growth falls faster than frequency | Aurora peaks at D120, then dips |
| Mechanisms | Fewer changers; larger losses | Changing users |
| Competing | Burst then steady; square root | Value really fell |
| Implication | Net per changer must halve | Same-user steps stay positive |
| Evidence | 0.52 (0.01 to 1.17) | They do: +2.8 at D120-D150 |
| Unidentified | Shape past D150 | Newer users' growth |
| Preprocessing | Equal windows, fixed users | Show both curves |
| Modelling | Keep several cases | Fit growth to same-user steps |
| Business | A range, not a point | Don't read the dip as lost value |

## 9. Is another experiment warranted?

**No.**
- The nearest shapes differ by 3.9 VTD at aurora D240. Seeing that takes 900 to 13,900 settled users, and none has reached D210.
- Constant value per changer (the activity model) and log on same-user steps were both tested in E1.
- "Burst then steady" was suggested by these data, so the same data can't test it.

## What would change a recommendation

Nothing here: the 37 observed values are means and need no growth shape. Wording only: aurora's D120 peak is mostly composition; the slowing case is one of several shapes that fit; don't say aurora grows like Market B.

## What stays unidentified

Event counts and sizes; growth shape past D150 (aurora) and D210 (dune); loss size; whether value growth is shared; newer users' later growth.

## Strongest argument against these conclusions

- **The shape tests lean on D30-D60,** which is high in aurora. From D60-90 to D120-150 its net growth shows no trend: +0.6 (−2.4 to 3.9).
- **"Can't tell" may be too cautious.** Log matches all three later aurora windows within error, with one parameter.
- **The p-values use a bootstrap covariance** that a few users shape, across many overlapping cohorts. Treat those near 0.02 as hints.
- **Same-user steps aren't neutral.** Each uses a different group, so their sum describes no real cohort. Aurora's chain gives 22.5 to D150, while the fixed cohort's D30-D150 growth is 12.1.
