# Mechanism A: what the segments are, and why they differ

> **Lead's correction.** Section 8, item 3 (aurora's growth nearer B than A) is not adopted. It rests on the D120 cohort and one user. Over D30-D150 Market C grew 12.1, against 8.8 in A and 55.0 in B.

Descriptive and retrospective. No forecast was fitted. Code: `research/mechanism_a.py` (21 s, seeded, identical on two runs). Tables: `results/mechanism_a_*.csv`. Intervals: 90% user bootstrap, probably too narrow.

*Settled* means `days_observed >= h + 13`. *Body* means values clipped at ±100, or shares. *Tail* means raw means and shares beyond 100. A *change* is a net VTD change between two horizons.

## Answer

1. **A segment is a label on a group of acquired users.** The data support nothing about what the label stands for. It accounts for 0.13% of the variation between users in D120 VTD.
2. **Segments differ early, in level and activity.** After correction for 162 tests, 14 of 90 body comparisons stand, all by D60. Only 1 of 72 tail comparisons does, and none is a raw mean.
3. **Raw mean gaps at D120 are not established.** They look large (up to 45 VTD), but a gap needs to be at least 52 to 83 to be found reliably.
4. **Differences in early user mix explain little of the mean gaps.** The rest sits within groups and, for growth, almost all beyond ±100, so it can't be told apart from a few users' luck.
5. **Ignoring maturity reverses a conclusion.** Dune looks the most active segment when it is nominally the least.
6. **No recommendation changes.**

## 1. What is being estimated

| Quantity | Definition | Required? |
|---|---|---|
| Segment LTV | E[V(h) \| segment], cumulative value per acquired user | **Yes**, eight segments, 17 horizons |
| Historical mature average | Mean V(h) over users with `days_observed >= h` | **Yes**, task step 1. It is the evidence, and the only value recommended |
| Expected value for future acquisitions | The same mean for users not yet acquired | Implied by using the curve to plan. Needs later arrivals to resemble mature ones |
| Market LTV | Sum over segments of weight × segment LTV | No |
| Individual conditional LTV | E[V(h) \| this user's history] | No |

**The historical mean equals the future mean only if cohorts are stable.** That is an assumption. Activity already contradicts it in aurora and borealis (section 4) and in dune (ws2).

**A market figure needs three more things:** planned acquisition shares as weights, all segments (only eight selected ones are supplied), and a value for every segment at that horizon. Mature-user counts are the wrong weights:

| Population (`weights.csv`) | Users | aurora | borealis | cobalt | dune |
|---|---|---|---|---|---|
| Arrived in the last 60 days | 5,935 | 43.9% | 43.4% | 8.9% | 0.6% |
| Mature at D120 | 5,915 | 34.1% | 33.0% | 14.8% | 14.1% |

Dune is 14% of mature users but under 1% of recent arrivals. On four segments the weighted D120 mean moves only from 13.8 to 12.4. Illustration only.

**Prediction time matters.** At acquisition only the segment is known. At D30, later *activity* is far better known: 7-13% of users with no early change move again by D120, against 85-93% of those with three changed intervals (`group_cells.csv`). Expected net value is not: the three-change group averages between -65 (cobalt) and +95 (aurora). The assignment asks for the segment curve, not a D30 update.

## 2. Population profile

Settled at D120, so every user has the same D7-D120 window (`profile.csv`; D30 and D60 also there).

| | aurora | borealis | cobalt | dune |
|---|---|---|---|---|
| Users | 1,635 | 1,628 | 808 | 804 |
| Median days observed | 173 | 157 | 175 | 247 |
| Median VTD, D7 → D120 | 4.5 → 4.7 | 4.4 → 4.7 | 4.5 → 4.7 | 4.6 → 4.7 |
| Zero VTD at D120 | 0.7% | 0.4% | 0.4% | 0.2% |
| Negative VTD at D120 | 11.1% | 10.6% | 12.7% | 8.7% |
| No change after D7 | 55.5% (53.6-57.4) | 58.0% (56.0-60.1) | 55.8% (52.8-58.8) | 61.8% (58.9-64.6) |
| 1 / 2 / 3+ changed intervals | 15 / 8 / 22% | 14 / 6 / 22% | 13 / 6 / 26% | 16 / 7 / 16% |
| Changed in D90-D120 | 15.6% | 15.7% | 19.4% | 13.4% |
| Mean absolute movement | 84 (49-129) | 85 (53-126) | 80 (45-127) | 32 (22-43) |
| Mean gains / losses | 60 / 24 | 39 / 46 | 33 / 47 | 24 / 8 |
| Gained / lost 100+ | 3.9 / 1.7% | 4.1 / 2.3% | 4.5 / 3.1% | 3.1 / 0.5% |
| Movement from top 1% of users | 61% | 61% | 57% | 48% |
| **Raw mean VTD** | 38.4 (17.0-65.4) | -4.9 (-40.0-18.4) | -6.8 (-40.2-19.1) | 32.3 (19.4-46.2) |
| Without the top user | 26.5 | 12.3 | 4.8 | 28.7 |
| **Clipped mean VTD** | 8.8 (7.4-10.0) | 8.2 (6.9-9.5) | 7.7 (5.8-9.8) | 12.3 (10.6-14.0) |

Raw means span 45 VTD, medians 0.03.

**Small segments, description only:**

| | Settled n at D30 / D60 / D120 | No change after D7, by D30 | Mean VTD D30 | Without top user |
|---|---|---|---|---|
| ember | 388 / 355 / 129 | 68% | 0.5 (-5.9 to 6.1) | 3.3 |
| fjord | 254 / 160 / 14 | 56% | 9.0 (-0.9 to 19.8) | 5.6 |
| grove | 67 / 44 / 5 | 76% | 3.4 (1.2 to 5.4) | 4.2 |
| harbor | 17 / 14 / 11 | 47% | -4.6 (-54.0 to 31.6) | 20.0 |

Fjord's D120 mean is 106 on 14 users, and 8.0 without one.

## 3. Finding 1: which differences are real? (H3)

1. **Observation.** Raw D120 means run from -6.8 to 38.4.
2. **Possible mechanisms.** Different processes, or one heavy-tailed process sampled four times.
3. **Hypotheses.** H3 (noise) against H1, H2 and H5.
4. **Implication.** Under H3, shuffled labels give gaps this large.
5. **Evidence.** Nine statistics × six pairs × three windows, 9,999 shuffles, Holm over all 162 (`permutation.csv`).

| Window | Body tests standing | Tail tests standing |
|---|---|---|
| D7-D30 | 9 of 30 | 0 of 24 |
| D30-D60 | 5 of 30 | 0 of 24 |
| D30-D120 | 0 of 30 | 1 of 24 |

| Difference | Status |
|---|---|
| Dune's level: clipped mean at D30 is 3.9 above aurora and 5.0 above borealis | **Established** for these users (Holm p = 0.016 each) |
| Cobalt changes more: 8.3 points above aurora at D7-D30, 5.9 at D30-D60 | **Established** (0.016, 0.030) |
| Dune has fewer 100+ moves than cobalt, D30-D120: 2.0% against 6.2% | **Established** here (0.016); not significant among same-period arrivals, where dune has 143 users |
| Any raw mean gap, any window | **Not established.** Smallest corrected p = 0.19 |
| Aurora's growth beyond cobalt's, 45.9 | Suggestive: p = 0.007 alone, 0.90 corrected; 23.6 without each top user |

**Power** at D30-D120: the smallest gap found 80% of the time.

| Statistic | One test | Corrected for this window's 54 tests | Largest seen |
|---|---|---|---|
| Share changing | 4-6 points | 6-9 | 5.2 |
| Clipped mean VTD | 3.2-4.6 | 4.8-6.4 | 4.6 |
| Raw mean VTD | 52-83 | 69-111 | 45.2 |

So "no raw gap established" means **undecided**, not equal. Gaps made by a few users are harder still to find.

6. **Unidentified.** Whether true means differ by less than about 50-80 VTD.
7. **Preprocessing.** Keep every user. Show a clipped mean beside the raw one.
8. **Modelling.** The data don't justify separate growth models per segment, nor prove that one shared model is right.
9. **Business.** Don't rank segments on raw means. Aurora's 43-VTD lead over borealis at D120 is 14 without each top user.

**The dune level gap is there from the start.** Dune's clipped mean leads aurora's by 4.3 at D7 and 3.5 at D120, for the same users. Its clipped D30-D120 change is no larger than the others' (2.1 against 2.2 to 4.0).

## 4. Finding 2: maturity and arrival period (H4)

**What happens if unequal maturity is ignored** (`maturity.csv`). "Ignored" reads each user's latest value whatever their age.

| | Rule | aurora | borealis | cobalt | dune |
|---|---|---|---|---|---|
| Median days observed | ignored | 83 | 82 | 127 | 242 |
| No change after D7 | ignored | 71.2% | 71.9% | 62.3% | **61.0%** |
| | official D120 | 57.2% | 59.2% | 55.5% | 61.2% |
| | settled D120 | 55.5% | 58.0% | 55.8% | **61.8%** |
| | settled, 133-200 days observed | 55.5% | 57.5% | 54.2% | 55.9% |
| Raw mean VTD | ignored | 13.4 | 1.5 | 1.2 | 27.9 |
| | settled D120 | 38.4 | -4.9 | -6.8 | 32.3 |
| | settled, 133-200 days observed | 38.4 | 10.1 | 1.1 | 36.3 |

- **Ignoring maturity reverses the order.** Dune goes from the fewest idle users to the most. Its users have been watched about three times as long as aurora's.
- **Equal age isn't equal arrival period.** Dune's extra idleness comes from users who arrived over 200 days ago. Among arrivals from the same period as aurora's, it disappears (55.9% against 55.5%, n = 143).
- **Borealis's negative mean belongs to older arrivals.** Its 467 users past 200 days average -51 at D60, mostly one user; the 133-200 day group averages 5.8.
- **Arrival groups differ within segments** (`cohorts.csv`). Share changing D30-D60, 133-200 days against 73-132: aurora 22.7% vs 14.5%, borealis 21.8% vs 14.4%.

**Status.** H4 is **established** for activity and **undecided** for mean value. **Unidentified:** calendar period, campaign change and user mix can't be separated. **Preprocessing:** compare segments under one age rule. **Modelling:** don't read a change in who is mature as growth. **Business:** long-horizon means describe earlier arrivals.

## 5. Finding 3: user mix or value within groups? (H1 against H2)

**Method.** Each segment's gap to the pooled mean of the four (4,875 settled users, weighted by user) is split exactly:

gap = Σ (p_s - p₀)(m_s + m₀)/2 [mix] + Σ (m_s - m₀)(p_s + p₀)/2 [within]

Groups use values to D30 only, with one set of cut-offs for all segments. They are the number of changed intervals (0-3), or no change plus thirds of movement among changers. The alternative is four bands of D30 value. This is an identity, not a causal split. Each segment is part of the reference, so gaps look smaller than between segments. Smallest cell: 32 users.

**By change count** (`decomposition.csv`):

| Outcome, D30-D120 | Segment | Gap | Mix | Within |
|---|---|---|---|---|
| Share changing, points | aurora | 0.7 (-0.8 to 2.2) | 0.5 (-0.4 to 1.4) | 0.2 (-1.0 to 1.4) |
| | borealis | -1.3 (-2.8 to 0.2) | 0.9 (0.0 to 1.9) | **-2.2 (-3.3 to -1.1)** |
| | cobalt | 3.2 (0.7 to 5.6) | **2.1 (0.5 to 3.8)** | 1.0 (-0.8 to 2.9) |
| | dune | -2.0 (-4.3 to 0.4) | **-4.9 (-6.2 to -3.7)** | **2.9 (1.0 to 5.0)** |
| Mean net change | aurora | 21.7 (7.7 to 37.0) | 0.4 (-0.6 to 1.6) | 21.3 (7.4 to 36.6) |
| | borealis | -12.9 (-35.5 to 4.3) | -0.8 (-3.9 to 0.9) | -12.1 (-32.5 to 4.1) |
| | cobalt | -24.2 (-51.8 to 0.6) | -0.6 (-4.0 to 2.3) | -23.6 (-50.9 to 0.0) |
| | dune | 6.3 (-5.7 to 20.2) | -1.9 (-4.5 to 0.8) | 8.3 (-2.9 to 20.8) |
| Mean VTD D120 | aurora | 23.0 (5.1 to 42.6) | 0.6 (-0.8 to 2.4) | 22.3 (4.7 to 42.0) |
| | borealis | -20.4 (-43.4 to -1.2) | -0.6 (-3.6 to 1.3) | -19.8 (-41.4 to -1.5) |
| | cobalt | -22.3 (-49.1 to 2.0) | 0.1 (-3.0 to 2.9) | -22.3 (-47.9 to 1.0) |
| | dune | 16.9 (0.3 to 34.4) | -3.3 (-6.5 to -0.4) | 20.2 (4.9 to 36.9) |

**How stable is it?**

| Check | Result |
|---|---|
| Other groupings, mean net change | Mix stays between -2.0 and +1.2 in all 12 cases; no interval goes beyond -4.8 to 3.1 |
| Other groupings, share changing | **Unstable for dune.** By D30 value, within is -1.5: it changes sign |
| Without each segment's top user, mean net change | Gaps become 8.7, -0.8, -14.9, -1.1. Aurora's and cobalt's intervals still exclude zero |
| Without the top 5 | 4.4, -1.5, -3.3, -2.6. Aurora 1.7 to 7.4 |
| Same arrival period | Aurora 13.8 (4.6 to 24.9) and cobalt -27.3 (-59.2 to -4.7), nearly all within. Dune's cells are too small (4-5 users) |
| Split at ±100, mean net change | Aurora's 21.7 is 0.9 below ±100 and 20.9 beyond. Cobalt's -24.2 is -0.9 and -23.3 |
| Split at ±100, mean VTD | Dune keeps a body gap of 3.3 (1.6 to 5.0), all within groups |

**Shuffling labels inside groups** tests whether segments still differ among similar early users (`conditional.csv`, 24 tests, uncorrected):

| Shuffled within | Share changing | Share moving 100+ | Raw mean change |
|---|---|---|---|
| Nothing | 0.062 | 0.0003 | 0.096 |
| Change count | 0.006 | 0.045 | 0.085 |
| Change count × arrival period | 0.045 | 0.041 | 0.085 |

**Reading**
- **H1** is **supported** for activity, but only with activity-based groups. Mix is 2.1 of cobalt's 3.2 points by change count, and 0.4 by D30 value. It is not a material source of the mean gaps *through these groups*. Unseen user types remain possible.
- **H2** is **supported, weakly,** for activity and large moves. For means it is **not identifiable**: the within part is large but made of tail values, and the shuffle test doesn't reject equality (p = 0.085).

**Consequences.** *Preprocessing:* don't reweight to a common mix. *Modelling:* stratifying by early activity can't repair the mean. Pooling growth across segments is neither supported nor excluded. *Business:* early mix tells you about later activity, with no demonstrated link to mean value.

## 6. The five explanations together

| | Would imply | Evidence | Status |
|---|---|---|---|
| H1 different user mix | Gaps shrink when groups are equalised | Cobalt's activity gap: two thirds is mix by change count, little by D30 value. Mean gaps: under 2 of about 20 VTD for aurora, borealis and cobalt | Supported for activity only, and depends on grouping |
| H2 different paths for similar users | Gaps remain inside groups | Remain for activity (p = 0.006) and 100+ moves (0.045) | Weakly supported; not identifiable for means |
| H3 noise and extremes | Shuffled labels match the gaps; top users decide them | Holds for every raw mean. Rejected for early level and activity | Can't be excluded for raw means |
| H4 maturity and arrival | Gaps move with the age or arrival rule | Idle order reverses; borealis goes from -4.9 to 10.1 | Established for activity |
| H5 different products or campaigns | Any of the above | Fits every pattern here, so none can test it | Not identifiable |

**To separate them:** arrival dates, campaign identifiers and acquisition-time attributes.

## 7. What an A or B curve would need

Supported A/B cells only (`transfer.csv`); Market C is settled.

| Condition | Visible in A/B? | What it shows |
|---|---|---|
| Similar user mix | No | Only counts and means |
| Similar starting level | **Yes** | D7, C against A: aurora 2.7 (1.5-3.8) vs 1.4, cobalt 5.4 (3.1-8.1) vs 2.4. A lies outside both. Dune 14.2 (5.4-23.1) contains A 7.7 and B 8.2 |
| Similar growth | **Yes, noisily** | D30-D120, aurora 23.4 (10.0-39.7) vs A 7.0, B 30.0. Dune 8.0 (2.8-14.3) vs A 11.6, B 21.6 |
| Frequency and size of changes | No | Mean growth mixes them |
| Tail | No | One winner and broad growth look alike |
| Cohort stability | Barely | Users at D120 as a share of D7: aurora A 86%, B 32%, C 33%. This mixes arrival history with maturity and isn't retention |
| Same lag and smoothing | Partly | Curves can't fall. Fjord B is flat in 10 of 16 steps, ember A in 4. The lag in A/B is unknown |

- **Neither market fits both segments.** Over D30-D120 aurora looks like B and dune like A. That argues against naming one donor market. Aurora's figure is 15.5 without one user and 18.9 under the official rule, and earlier backtests favoured A (`agent_b_findings.md`).
- Agreement wouldn't show similar users. Fjord's 39.9 looks like B's 43.7, but is 2.7 without one of its 14 users.

**Implication:** A and B can contradict a level or a growth rate. They can't supply one. Keep them as named cases.

## 8. What changes

**No value or status changes.** Three qualifications:
1. Don't rank segments on raw means.
2. Dune's curve describes early arrivals: 14% of mature users, under 1% of recent ones.
3. Where Market B is unsupported (aurora D240-D270), say that Market C's own growth to D120 was nearer B than A.

**Still unidentified:** what segments represent; whether true means differ; whether within-group gaps reflect unseen types, different processes or luck.

**Strongest arguments against these conclusions**
- *The tail is the business.* Body statistics describe the 92-93% of users within ±100, who barely affect the mean. If segments differ in how often they bring extreme winners, these tests would mostly miss it.
- *Aurora may really grow faster.* Its gap survives matched arrivals and removal of five users. Correction over 162 overlapping tests is severe, and one planned test against cobalt would have passed.
- *The mix result depends on coarse groups.* Finer early features could move more of the gap into mix, and dune shows the split can change sign.
- *These are the same users studied in every earlier round.*
