# Workstream 3: mathematical foundations and literature

**Question.** Which methods fit two-sided heavy tails, staggered maturity, four usable segments and two smoothed references? What do they assume, how do they fail here, and which explanations compete with ours?

**Method.** Derivations, primary-source review, and seeded checks in `research/ws3_theory.py` (about 20 seconds). Simulations are synthetic and not tuned to Market C. Only `drift_precision()` and `cell_influence()` read Market C, to see whether the protocol's tests can work.

**Source marks.** [O] opened and checked; [S] supported by a search result only; [D] derived here.

## Findings

### F1. For the raw mean, tail adjustment trades variance for a bias we cannot measure
- **Status:** established (theory, simulation).
- **Evidence:** The mean has mean-squared error σ²/n if variance is finite ([Lugosi & Mendelson](https://arxiv.org/abs/1906.04280) [O]). Winsorising shifts the target by E[clip(V)] − E[V] = E[(lo−V)⁺] − E[(V−hi)⁺] [D], which is zero only if tail excesses balance. Simulated, tail index 1.5, n = 3,000:

| Tails | Estimator | Median bias | Median abs. error | 95th pct. error |
|---|---|---|---|---|
| symmetric | raw | -0.05 | 0.44 | 2.24 |
| symmetric | winsor 0.5% | 0.00 | 0.19 | 0.56 |
| skewed to gains (truth 6.40) | raw | -0.17 | 0.49 | 2.18 |
| skewed to gains | winsor 0.5% | -0.47 | 0.47 | 0.97 |
| skewed to gains | Pareto splice, top 0.4% | -0.08 | 0.64 | 3.99 |

- **Mechanism:** a few users carry most of the variance.
- **Competing explanation:** tails are symmetric, so capping is harmless. Market C cannot settle this: the sign of the tail sum rests on a handful of users.
- **Implication:** winsorising mostly reduces large errors, not typical error, when tails are skewed. A Pareto splice targets the raw mean, but did no better than the raw mean even with a correct threshold.
- **Test:** compare estimators on repeated half-samples against the other half's raw mean, scored by squared error. If winsorising does not win in most segments, drop it.
- **Limitation:** half-samples share the same few extremes, so the test is weak.
- **Modelling:** raw mean as reference; winsorised value as a labelled sensitivity.

### F2. Bootstrap intervals are too narrow, and one user often holds most of the variance
- **Status:** established that influence is extreme; whether variance is infinite is **not identifiable**.
- **Evidence:** With infinite variance the bootstrap of the mean has a random limit ([Athreya 1987](https://projecteuclid.org/euclid.aos/1176350371) [S]; restated in [Taddy et al.](https://arxiv.org/abs/1602.08066) [O]). Simulated coverage of nominal 80% / 95% intervals at n = 500: 46% / 63% (index 1.2), 69% / 86% (1.5), 76% / 91% (2.5).
- Let R² = max d²/Σd², one user's share of the sum of squares. Then R is the leave-one-out shift in standard errors [D]. It tends to 0 as n grows only if variance is finite. At n = 5,000 the simulated median is 0.003 (normal), 0.08 (index 2.5) and 0.35 (index 1.5).
- In Market C, R² exceeds 0.25 in 32 of 43 count-eligible cells and 0.5 in 13. Borealis D60 is 0.91 with 3,025 users.
- **Mechanism:** tail index near or below 2. **Competing:** finite variance plus one recording error; a finite-variance mixture also produces high R² at these sample sizes.
- **Implication:** adding users does not shrink error at the 1/√n rate, so 500 FTDs says little about precision.
- **Test:** R² should fall steadily as random subsamples grow; if not, finite-variance intervals are not credible.
- **Limitation:** horizons share users, so the 43 cells are not independent.
- **Modelling:** call bootstrap intervals lower bounds; do not correct them with a guessed tail index.

### F3. Inverse-probability weighting adds nothing here; paired increments remove only part of cohort bias
- **Status:** established algebraically; the direction of Market C's drift is a hypothesis.
- **Derivation:** let T be days observed and Δ_k = V(n_k) − V(n_{k−1}).
  - Mature mean: E[V(n) | T ≥ n].
  - Paired increments: Σ_k E[Δ_k | T ≥ n_k].
  - IPW with P(T ≥ n) estimated by the mature share: (1/N) Σ 1{T ≥ n}V/(N_n/N), which **is** the mature mean.
  - All three equal E[V(n)] if T is independent of the value path.
- **Evidence:** simulated D150 bias (truth 20):

| Drift across cohorts | Mature mean and IPW | Paired increments |
|---|---|---|
| none | -0.14 | -0.10 |
| early level only | 1.75 | -0.02 |
| later growth only | 5.03 | 2.82 |

- SD is also lower for increments, 0.98 vs 1.32 without drift.
- **Literature:** censored-cost estimators assume censoring is independent of the cost process ([Chen & Zhao](https://pmc.ncbi.nlm.nih.gov/articles/PMC3882135) [O]). Chain ladder assumes independent cohorts, which calendar effects break ([Mack 1993](https://www.casact.org/library/astin/vol23no2/213.pdf) [O]).
- **Mechanism:** acquisition quality changed over time. **Competing:** a calendar event hit all cohorts at once; age, cohort and calendar effects are collinear, so these are not separable without further assumptions.
- **Test:** for each step, compare paired increments of older and newer cohorts that are both mature. A difference means increments are biased too.
- **Limitation:** the latest increments have no newer cohort to compare against.
- **Modelling:** report the mature mean and increment sum together; their gap measures early-level drift. Use *additive* increments: multiplicative factors fail when levels are near zero or negative.

### F4. Expected net value need not be monotone, and imposing it biases upward
- **Status:** established.
- **Derivation:** E[V(n)] = ∫₀ⁿ S(t)m(t)dt, with S the active share and m net value per active user per day. It is monotone only if m ≥ 0 throughout. Net value can be negative, so cumulation alone does not guarantee it.
- **Evidence:** the maximum of sample means overestimates the true maximum on average ([van Hasselt](https://arxiv.org/abs/1302.7175) [O]). Simulated bias in standard errors at D150:

| Truth | Constraint | D150 | D360 after OLS |
|---|---|---|---|
| flat | isotonic | +0.40 | +1.02 |
| flat | running maximum | +0.57 | +1.34 |
| falls 1 SE | running maximum | +1.16 | +2.84 |

- **Mechanism:** the running maximum keeps every upward error. Isotonic regression pools neighbours to weighted averages ([Geyer notes](https://www.stat.umn.edu/geyer/8054/notes/isotonic.pdf) [O]), so it is less biased but still high at the end.
- **Competing explanation:** true curves do rise and observed falls are noise. With one user holding most variance, this is often plausible.
- **Test:** does any paired increment interval lie wholly below zero? Because intervals under-cover, also require it to hold after removing the top user.
- **Limitation:** the supplied A/B curves are already constrained, so their own upward bias cannot be recovered.
- **Modelling:** publish unconstrained values. If a constraint is needed, prefer weighted isotonic and report the change.

### F5. A linear trend overshoots badly if growth slows
- **Status:** the bias is established; which growth shape holds is a hypothesis.
- **Derivation:** growth rate is G′(n) = S(n)m(n). Linear needs S·m constant. Slowing needs activity to decay faster than value per active user grows; speeding up needs the reverse. Under shifted-beta-geometric retention, S(n) ~ n^−β, so constant m gives G ~ n^(1−β) for β < 1, log n for β = 1, and a plateau for β > 1.
- **Evidence:** noise-free error at D360 (truth 100):

| Growth | OLS fitted to D150 | Flat from D150 | OLS fitted to D210 |
|---|---|---|---|
| linear | 0 | -58 | 0 |
| power 0.8 | +17 | -50 | +11 |
| power 0.5 | +40 | -35 | +25 |
| logarithmic | +69 | -21 | +42 |
| exponential decay, 60 days | +121 | -8 | +74 |
| power 1.3 | -23 | -68 | -17 |

- Fitted to D150, the D360 forecast weights D150 at 1.45, D120 at 1.01 and D7 at -0.65. Early dense horizons pull the slope, and late noise is amplified.
- **Mechanism:** churn. **Competing:** survivors are high-value users, which can keep S·m constant.
- **Test:** compare increments per day across D30-D90, D90-D150 and later; linear growth requires equality.
- **Limitation:** A/B curves with fitted or smoothed points favour linearity by construction.
- **Modelling:** OLS and flat bracket the truth only for growth between flat and linear. Treat them as scenarios, not an interval.

### F6. Two markets cannot pin down a third
- **Status:** established, conditional on markets being exchangeable.
- **Evidence:** from supported D30-to-D180 growth, the log-scale SD is 0.58 (aurora), 0.23 (dune), 0.49 (ember) and 0.30 (iris), each with one degree of freedom. The 80% range for a new market is a factor of 8.8, 2.4, 6.4 and 3.1 each way. Pooling four segments gives 2.2.
- Pooling treats segments as independent. B is steeper in all four, which points to a shared market effect, so 2.2 is optimistic.
- Gelman finds the usual flat prior too weak with three groups and advises care below about five ([Gelman 2006](https://econwpa.ub.uni-muenchen.de/econ-wp/em/papers/0404/0404001.pdf) [O]).
- **Mechanism:** market-level growth differs. **Competing:** smoothing, different acquisition periods, or extremes in B.
- **Test:** whether Market C's own growth falls inside the A-B range. Passing is weak evidence, given F7.
- **Limitation:** A/B have no standard errors, so sampling noise is mixed into these SDs.
- **Modelling:** A and B give scenarios. Partial pooling would return its prior. Additive transfer is defined at low levels but assumes equal increments in currency; multiplicative transfer assumes equal proportional growth.

### F7. Market C cannot confirm shape transfer
- **Status:** established.
- **Evidence:** with zero true drift, passing the ±25% band at 80% power needs a log-drift SD near 0.075. At 0.15 or more, power is zero. Bootstrap SDs are 0.36 (aurora) and 0.29 (dune). For borealis and cobalt the late mean is negative, so the ratio is undefined.
- **Implication:** H5 will come out undecided everywhere, whatever the truth.
- **Competing explanation:** none needed; this is a power limit, not evidence against transfer.
- **Test:** power can be rechecked if more users mature.
- **Modelling:** the current M3 and M4 adoption route is closed in practice. Say so rather than run a test that cannot pass.

### F8. A four-segment backtest cannot select a method
- **Status:** established (simulation, assuming normal errors with correlation 0.5 between methods).
- **Evidence:** the 3-of-4 rule adopts an equally good challenger 31% of the time (5/16). With truth noise twice the incumbent's error, it adopts a challenger with 1.5x the error 22% of the time, and one with half the error only 42%.
- Squared error ranks methods correctly on average against an unbiased noisy truth: E(f−Y)² = (f−θ)² + Var(Y) when forecast and noise are independent [D]. Patton shows squared error is robust to noisy proxies while absolute error can mislead ([working paper](https://www.nber.org/~confer/2006/si2006/efww%5Cpatton.pdf) [S]).
- **Limitation:** pseudo-snapshots share users between forecast and truth, which breaks that independence.
- **Modelling:** use the backtest to reject methods with large one-sided errors, not to rank close ones.

## Method applicability

| Method | Key assumption | Failure here | Use |
|---|---|---|---|
| Raw mature mean | Exchangeable cohorts; finite mean | One-user dominance | **Reference** |
| Paired additive increments | Exchangeable *increments* | Late-growth drift | **Shortlist** |
| Winsorised or trimmed mean | Balanced tail excess | Unmeasurable bias | Sensitivity |
| Median of means | Finite variance; many blocks | Estimates the block median when skewed | Diagnostic |
| Catoni | Finite variance, known scale | Scale is itself unstable | Not needed |
| Pareto splice | Tail index above 1; right threshold | Few tail users; two tails | Sensitivity at most |
| IPW / Bang-Tsiatis | Independent censoring | Identical to the mature mean | Drop |
| Chain-ladder ratios | Positive, stable factors | Negative and near-zero levels | Drop |
| OLS trend | S·m constant | Overshoots if growth slows | Incumbent scenario |
| Power or saturating curve | Smooth decay of S·m | Shape weakly identified | **Shortlist**, as scenarios |
| BG/NBD, Pareto/NBD | Transaction recency and frequency ([BG/NBD paper](https://www.brucehardie.com/papers/bgnbd_2004-04-20.pdf) [O]) | Inputs not supplied | Inapplicable |
| Gamma-Gamma | Positive gamma spend per transaction ([note](http://www.brucehardie.com/notes/025/gamma_gamma.pdf) [O]) | Net value can be negative; no transactions | Inapplicable |
| Shifted-beta-geometric | Observed discrete renewal ([paper](https://faculty.wharton.upenn.edu/wp-content/uploads/2012/04/Fader_hardie_jim_07.pdf) [S]) | No renewals; value changes are only a proxy | Motivates curve shape |
| Zero-inflated lognormal | Zero or positive value ([paper](https://arxiv.org/abs/1912.07753) [O]) | Negative values; built for feature-based prediction | Inapplicable |
| Empirical Bayes across markets | Several exchangeable groups | Two references | Drop |
| Reference scenarios | Shape transfers | Untestable here (F7) | Scenario only |

## Protocol challenges

| Current rule | Problem | Proposed replacement |
|---|---|---|
| H1: falsified if shifts stay under 25% | Depends on how close the mean is to zero | R² = one user's share of the sum of squares |
| H2: one increment interval below zero | Multiple looks; intervals under-cover | Require it to survive top-user removal; report the number of steps tested |
| H3: trimmed mean or median at D7/D30 | Medians can match while the raw mean differs, and the reverse | Keep as a *composition* test; add paired later increments by cohort; state that raw-mean drift is untestable when tails dominate |
| H4: loses to a flat line | Both can be wrong in opposite directions (F5) | Test equality of increments per day |
| H5: ±25% band | Zero power (F7) | Record as not testable; references are scenarios only |
| 25% influence gate | Equivalent to R > 0.25·\|mean/SE\|. Aurora D60 passes with one user holding 53% of variance | Fragile if R² > 0.25 **or** the sign flips |
| 80% interval wider than 2x the estimate | Equivalent to a test that the mean differs from zero: it blanks precise values near zero | Maximum interval width in currency units, set by the business |
| 3 of 4 segments | 31% false adoption when methods are equal | Reject on large one-sided squared error relative to truth noise; otherwise keep the simplest |
| Median absolute error | Can misrank against skewed, noisy truth | Squared error, with truth variance shown; list segments individually |
| Placebo: matched beats mismatched | Four segments give 24 pairings, so the smallest possible p-value is 0.042 | Keep as a descriptive check; never an adoption condition |

The R² limit of 0.25 (one user moves the mean by half a standard error) is a judgement made after seeing the data. It would flag 32 of 43 count-eligible cells (the sign-flip rule adds none), versus 16 under the current gate.

**A stability warning.** Aurora D180 passes the current gate partly because the user who dominates D30-D120 was observed for only 134 days and drops out. A cell can look stable because an extreme user is too young to count.

## Competing hypotheses to carry forward
1. **Level drift, not growth:** older cohorts started higher, so the mature mean overstates later horizons. Predicts the mature mean sits above the increment sum.
2. **Survivor value:** growth comes from a shrinking group of heavy users, not steady activity. Predicts falling change rates and rising size per change.
3. **Zero-drift noise:** beyond some horizon the true increment is near zero and observed movement is tail noise. Predicts increments per day change sign when one user is removed.
4. **Market effect, not segment effect:** B grows faster across all segments. Predicts matched and mismatched segment shapes transfer equally well.

## Not verified
- Patton's treatment of absolute error: search summaries only, as the PDF would not download. The squared-error identity is derived here.
- Athreya's original paper was not opened; the claim is confirmed in Taddy et al.
- Bang & Tsiatis (2000) and Lin (1997) were read only through later papers.
- The Pareto splice is our own simple version, not a published implementation.
