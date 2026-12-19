# AI prompt record

## My approach to using AI

I used Claude Code and OpenAI Codex for exploratory analysis, implementation, statistical investigation, review and documentation. I started with the business question and asked the agents to examine the supplied data before selecting models. I asked them to compare competing explanations, state their assumptions and look for evidence that challenged earlier conclusions.

After the initial modelling and validation work, I still wanted to understand how the observed curves arose. Why did some users follow very different value trajectories? Could we identify extreme users early? How much of a curve reflected changes in who was eligible at each horizon?

I requested further analysis of population composition, positive and negative value changes, and the limits of what VTD records reveal. One finding shaped my decision about behavioural features. Early changes helped predict whether value would move again, but did not reliably improve estimates of average net growth.

I also requested a review of six proposed extrapolations for aurora and dune. The historical tests started earlier in the user lifecycle than the proposed extensions, and a few users had considerable influence on the starting values. I accepted the decision to present scenarios without selecting a preferred point.

Separate AI agents recalculated key results. The checks also included sensitivity analyses, retrospective backtests, automated tests and notebook reruns. These checks can catch errors, but they reuse the same data and cannot independently establish future accuracy.

I reviewed the key numerical findings, the assumptions behind the modelling decisions and the limitations of the final recommendations. I take responsibility for the submitted analysis and its conclusions.

## Examples of AI-assisted decisions and corrections

| Initial suggestion | Concern or validation | Final decision |
|---|---|---|
| Use early behaviour to estimate LTV | On newer users, grouping by early change count increased individual squared error for net growth by about 7%. | Use behaviour to explain variability and retain the raw mean for historical value. |
| Provide six conditional point estimates | The review checked test origins, historical coverage and sensitivity to starting values. No growth method passed the preset rules. | Present all six as scenarios without a preferred estimate. |
| Measure tolerance using half the interval width | For asymmetric intervals this can understate the distance to the farther endpoint. | Use the larger endpoint distance. At 20 VTD, 35 of 37 historical references qualify, down from 36. |
| Interpret VTD changes as user activity | The data dictionary provides no login or transaction records. | Describe recorded VTD changes without inferring engagement or betting volume. |
| Read the observed curve as growth among the same users | From D120 to D150, aurora’s observed mean fell by 4.5 while matched users gained 2.8. | Report the effect of changing eligibility separately from within-user growth. |
| Select a slowing-growth curve | The observed changes also fit an early burst followed by steady growth. The two shapes imply different D240 values for aurora. | Keep slowing growth as one scenario and explain the competing assumption. |

## Record conventions

Sections 1–8 record the Claude Code research workflow (Claude Opus 5.5). Local paths are shortened to `<project>` and `<scratch>`. The subsequent Codex entries identify English translations of requests originally written in Traditional Chinese. Historical prompts describe the files and decisions at that time. The current submission includes the supporting notebook and an English report.

## 1. Project setup and research protocol (2026-12-19)

**Prompt**

> Act as the lead researcher for this project.
>
> Read the assignment, data dictionary, repository and available datasets.
>
> Before implementation:
>
> - Identify the research objectives, deliverables, constraints and target estimand.
> - Define measurable acceptance criteria and identify what cannot be validated.
> - Establish a research protocol, validation strategy and model adoption criteria.
> - Set up the Python environment using uv, JupyterLab and justfile.
> - Document the project rules in AGENTS.md, OBJECTIVE.md and PROTOCOL.md.
>
> Follow this research methodology:
>
> Observation → Data Generating Process → Hypothesis → Mathematical Implication → Model Design → Falsification.
>
> Do not treat assumptions as established findings. Present the research plan, key ambiguities and consequential decisions for review before proceeding.

**Output used:** environment, `AGENTS.md`, `OBJECTIVE.md`, `PROTOCOL.md`.

**Checks:** data checksums; a test notebook ran in the locked environment; the production extrapolation was re-implemented and matched all 25 extrapolated A/B cells within 0.01.

**Corrected at review:** the proposed winsorised headline was withdrawn, the monotonic constraint suspended, and count eligibility separated from reliability. See the amendment log in `PROTOCOL.md`.

## 2. Exploratory research (2026-12-19)

**Prompt**

> Proceed with exploratory research using the existing OBJECTIVE.md and PROTOCOL.md, with the following revisions.
>
> **Decision constraints**
>
> - Preserve the raw mean as the reference estimand if the objective is expected net value. Treat winsorization as a candidate estimation method, not an approved default.
> - Respect the 500-user threshold wherever explicitly required by the assignment. Evaluate statistical reliability separately from sample-count eligibility.
> - Do not enforce monotonicity until its underlying assumptions and potential bias have been investigated.
> - Allow unsupported estimates to remain blank where the assignment permits. Clearly distinguish estimates, scenarios and unsupported extrapolations.
>
> **Research methodology**
>
> Observation → Data Generating Process → Hypothesis → Mathematical Implication → Model Design → Falsification.
>
> Build on the existing findings rather than repeating completed exploration.
>
> Coordinate independent research agents across three complementary workstreams:
>
> 1. **Statistical properties and data reliability**
>    - Investigate extreme-value influence, distributional properties, cohort maturity, sample stability and estimation uncertainty.
>    - Determine whether extreme observations reflect plausible user behaviour, data anomalies or mechanisms that cannot be identified from the available evidence.
>
> 2. **Data generating mechanisms and cross-market transferability**
>    - Explore all available variables beyond aggregated revenue.
>    - Where identifiable, decompose cumulative value into user activity, retention, activity duration, value conditional on activity and user heterogeneity.
>    - Investigate which mechanisms explain the observed differences between Markets A, B and C.
>    - Distinguish transferable patterns from market-specific behaviours.
>
> 3. **Mathematical foundations and literature**
>    - Review relevant statistical methods based on the observed data properties.
>    - Identify their assumptions, mathematical implications, failure modes and applicability to this dataset.
>    - Challenge proposed explanations and identify competing hypotheses.
>
> For each finding, document:
>
> - Supporting evidence and uncertainty.
> - Potential data generating mechanisms.
> - Competing explanations.
> - Mathematical implications.
> - Falsifiable hypotheses and proposed validation methods.
> - Data limitations and modeling implications.
>
> Build a reproducible exploratory notebook with appropriate visualizations and diagnostic experiments. Do not select or fit the final forecasting model yet.
>
> Record each agent's research question, method, evidence and findings in note.md. Update the existing research protocol where necessary, preserving a decision history.
>
> Initialize and maintain the required AI prompt record. Initialize local version control if appropriate, but do not publish anything externally.
>
> Finally, explain the findings using the Feynman technique. Present prioritized hypotheses, candidate model families, proposed falsification tests and unresolved decisions.
>
> Stop at the research review checkpoint before proceeding to final model development.

**Delegation:** three research agents ran in parallel, each with the full session context. Their prompts, written by the lead AI:

### WS1 statistics and reliability

> You are the Workstream 1 agent: statistical properties and data reliability of Market C. Work directly; do not delegate.
>
> Research question: how reliable is the raw mean in each Market C cell, what drives its instability, and are the extremes plausible behaviour, anomalies, or not identifiable?
>
> Cover, building on (not repeating) the existing findings:
> - Distribution shape of VTD and of between-horizon increments: centre, atoms/repeated values, both tails separately (Hill estimates with threshold-stability, log-log survival), whether variance looks finite, and what that implies for the CLT and the 500 rule.
> - Influence: top-k curves, concentration, how many users it takes to move each supported cell by 25%; trajectories of the named extreme users (user_04812, user_01782, user_02377, user_06403, user_12686, user_07420, user_04719 and others you find). Are the jumps single-interval or accumulated? Do they look like scale errors, sign flips, duplicates, or a continuous tail? State what is not identifiable.
> - Stability: split-half and subsample behaviour of the mean versus n; the n that would be needed for a useful standard error.
> - Uncertainty: compare normal, percentile bootstrap, bootstrap-t and m-out-of-n intervals. Estimate real coverage by simulation using a plausible heavy-tailed population, and say how the conclusion depends on that population.
> - Candidate tail estimators (raw, winsorised, trimmed, median-of-means and similar) judged on bias, variance and RMSE for the RAW MEAN. No estimator may be declared the default.
> - Cohort maturity: tests of H3 at early horizons with permutation tests, correcting for multiple comparisons, separating the bulk (median, trimmed mean) from the mean; check gradual drift against days_observed, not just one split. Note that cohort age and calendar time cannot be separated.
> - Monotonicity bias: simulate how much cumulative-maximum and isotonic smoothing bias a mean curve when the truth is flat, rising or falling, at the observed noise levels.
>
> Rules:
> - Follow AGENTS.md and the amended PROTOCOL.md. Use research/common.py (its load_c already nulls immature values). Run scripts with `PYTHONPATH=research uv run python research/<file>`.
> - Write only research/ws1_statistics.py and research/ws1_findings.md. Do not edit any other project file, add packages, use git, or publish anything. Scratch work goes in the scratchpad under ws1/.
> - The script must be seeded, expose functions that return polars DataFrames so a notebook can import them, print its main tables under `if __name__ == "__main__"`, and finish in about a minute. Two other agents are running at once, so use at most 3 processes.
> - Do not select or fit a forecasting model for D360.
>
> In ws1_findings.md: research question, method, then for each finding: evidence with numbers and uncertainty, status (established / hypothesis / not identifiable), possible mechanism, competing explanation, mathematical implication, falsifiable test, limitation, modelling implication. Include results that contradict the current protocol. Keep it tight.
>
> Your final reply: the 5-8 most important findings with their key numbers, anything that corrects an existing claim, the function names the notebook should import with what each returns, and any check that failed or was skipped.

### WS2 mechanisms and transferability

> You are the Workstream 2 agent: data generating mechanisms and cross-market transferability. Work directly; do not delegate.
>
> Research question: what can the supplied data say about how value builds up over time in Market C, and which patterns, if any, carry over from Markets A and B?
>
> Cover, building on (not repeating) the existing findings:
> - List exactly which variables exist and what each can identify. The only user-level fields are segment, days_observed and VTD at 17 horizons; A and B are aggregates with no user data. State plainly what cannot be decomposed (deposits, sessions, true retention, zero-net activity).
> - Using mature users only, define activity by proxy: a nonzero change in VTD between horizons. Explain its error (activity netting to zero is missed, interval lengths differ: normalise for this). Decompose the mean increment as P(active) x E[change | active], and where useful into gain and loss parts, by segment and interval, with uncertainty.
> - Persistence: last-change horizon, share still active at later intervals, probability of activity given activity in the previous interval versus none (heterogeneity versus state dependence), reactivation. Handle censoring correctly and use fixed cohorts so changing cohort mix is not mistaken for decay.
> - Heterogeneity: never-changing users after D7, the share of later value from a small active group, whether early value predicts later activity or later value. Explain the bulk's structure, including repeated values.
> - Semantics check: the immature columns are carried forward at short horizons but hold partial accrual from D90. Investigate (read the raw parquet directly for this check only) and say whether it threatens the days_observed eligibility rule, for example through an off-by-some-days snapshot.
> - A/B versus C: compare levels and shapes only on supported, observed, overlapping cells, with C's uncertainty. Show both ratio and additive-gap views. Check whether A/B flat stretches and jumps look like smoothing artefacts, and how that limits shape comparison. Decompose A/B curve growth into what aggregates allow, including how much changing ftd_count (cohort mix) could contribute.
> - Transfer: A-to-B agreement for aurora, dune, ember and iris, with a mismatched-segment placebo. With so few pairs, report every pair rather than a p-value alone. Evaluate H5 using the protocol's equivalence rule (drift interval within +/-25%).
> - Say which mechanisms could explain A/B/C differences (retention, value per active user, mix, tail luck, smoothing) and which the data can tell apart. Separate transferable patterns, market-specific ones, and undecided.
>
> Rules:
> - Follow AGENTS.md and the amended PROTOCOL.md. Use research/common.py (its load_c already nulls immature values; load_ref has a `supported` flag). Run scripts with `PYTHONPATH=research uv run python research/<file>`.
> - Write only research/ws2_mechanisms.py and research/ws2_findings.md. Do not edit any other project file, add packages, use git, or publish anything. Scratch work goes in the scratchpad under ws2/.
> - The script must be seeded, expose functions that return polars DataFrames so a notebook can import them, print its main tables under `if __name__ == "__main__"`, and finish in about a minute. Two other agents are running at once, so use at most 3 processes.
> - Do not select or fit a forecasting model for D360.
>
> In ws2_findings.md: research question, method, then for each finding: evidence with numbers and uncertainty, status (established / hypothesis / not identifiable), possible mechanism, competing explanation, mathematical implication, falsifiable test, limitation, modelling implication. Include results that contradict the current protocol. Keep it tight.
>
> Your final reply: the 5-8 most important findings with their key numbers, anything that corrects an existing claim, the function names the notebook should import with what each returns, and any check that failed or was skipped.

### WS3 mathematics and literature

> You are the Workstream 3 agent: mathematical foundations and literature. Work directly; do not delegate, except that you may use the web-fetch agent type to read a page.
>
> Research question: given the observed data properties (heavy two-sided tails, staggered maturity, about four usable segments, two smoothed aggregate references), which statistical methods apply, what do they assume, how do they fail here, and which explanations compete with ours?
>
> Review primary sources through web search (load WebSearch via ToolSearch; standard mode first, several searches in one turn). Cite only sources you actually opened or whose search result supports the claim, with URL, and mark which. Literature informs method only; no outside market data. Never put the user's details, project name or data values in a query.
>
> Topics:
> - Mean estimation under heavy tails: winsorising/trimming bias versus variance, Catoni and median-of-means, the finite-variance condition, bootstrap failure when variance is infinite, and semiparametric tail (Pareto) mean estimation. Which of these still target the raw mean, and under what symmetry or moment conditions, given that our tails may be asymmetric?
> - Staggered maturity: incremental and chain-ladder estimators, censored cumulative cost/value estimation (for example Bang-Tsiatis and Lin), and the independent-censoring or exchangeable-cohort assumption. Show algebraically what the mature-user mean, the paired-increment sum and inverse-probability weighting each estimate, when they agree, and what cohort drift does to each.
> - Monotone constraints: isotonic regression versus running maximum, bias of the maximum of noisy means, and whether theory supports monotone expected NET value (it does not follow from cumulation alone).
> - Linear extrapolation of cumulative value: which retention and value-per-active process implies linear, concave (saturating, power-law) or convex growth; derive the mapping. Include the bias of fitting OLS on unevenly spaced and correlated cumulative points after smoothing.
> - Customer lifetime value models (BG/NBD, Pareto/NBD, Gamma-Gamma, shifted-beta-geometric, zero-inflated lognormal): the inputs each needs and whether this dataset supplies them, including negative values.
> - Transfer and small-group pooling: multiplicative versus additive shape transfer, partial pooling or empirical Bayes with few groups, what two reference markets can and cannot identify about between-market variance.
> - Forecast evaluation with few dependent folds and noisy truth: how noise in the truth affects method ranking, and what a backtest with four segments can show.
>
> Challenge the current protocol directly: attack each of H1-H5, the 25% influence gate, the +/-25% equivalence band, the 80%-interval blanking rule, the 3-of-4 segment rule and the placebo test. Offer competing hypotheses and concrete replacements where justified.
>
> Also write small seeded simulations or numeric checks for the two or three claims that matter most here, such as the bias of OLS extrapolation under saturating growth and the probability that a 3-of-4 rule picks the worse method under realistic noise. Keep them synthetic, and do not tune them to the Market C data or fit a D360 forecasting model.
>
> Rules:
> - Follow AGENTS.md and the amended PROTOCOL.md. Use research/common.py if needed. Run scripts with `PYTHONPATH=research uv run python research/<file>`.
> - Write only research/ws3_theory.py and research/ws3_findings.md. Do not edit any other project file, add packages, use git, or publish anything. Scratch work goes in the scratchpad under ws3/.
> - The script must be seeded, expose functions that return polars DataFrames so a notebook can import them, print its main tables under `if __name__ == "__main__"`, and finish in about a minute. Two other agents are running at once, so use at most 3 processes.
>
> In ws3_findings.md: research question, method, then for each finding: evidence with numbers, citation or derivation, status (established / hypothesis / not identifiable), possible mechanism, competing explanation, mathematical implication, falsifiable test, limitation, modelling implication. Add a table of method, assumptions, failure mode and applicability here, and the protocol challenges with proposed replacements. Keep it tight.
>
> Your final reply: the 5-8 most important conclusions with their key numbers, recommended protocol changes, a method applicability shortlist, the function names the notebook should import with what each returns, and anything you could not verify.

**Output used:** `research/`, `note.md`, `notebooks/exploration.ipynb`, amendments to `PROTOCOL.md`.

**Checks**
- The 13-day value lag was found by two agents separately, then confirmed from the raw file without their code.
- Ten headline figures were recomputed independently and matched.
- All three agent scripts were rerun by the lead. Links in the literature review were requested: 12 of 13 resolved, and the Patton paper was blocked.

**Corrected or downgraded**
- *Recency effect* (workstream 2): disappears when a 30-day gap separates the windows, so it is no longer claimed.
- *Variance "probably infinite"* (workstream 1): reduced to a hypothesis, because workstream 3 showed the data can't settle it.
- *Daily unit range* (workstream 2): the quoted 0.927-0.971 omits poorly fitted days, the lowest being 0.868.
- *Protocol claims* on immature columns and D7 cohort medians were wrong and have been replaced.
- *Linear growth* (H4): the lead added a direct test, which contradicts it in dune.

## 3. Model research and validation (2026-12-19)

**Prompt**

> Act as the lead researcher and proceed from the completed exploratory research checkpoint.
>
> Read OBJECTIVE.md, PROTOCOL.md, note.md and notebooks/exploration.ipynb. Build on the established findings without repeating completed exploration.
>
> **1. Approve the protocol revisions with the following conditions**
>
> - Preserve the assignment's official maturity counts. Use the provisional 13-day settled rule for model estimation and evaluate sensitivity to alternative maturity assumptions.
> - Preserve the raw mean as the reference estimand. Do not exclude extreme observations or replace the estimand without supporting evidence.
> - Use the proposed fragility rule as a diagnostic, not an automatic exclusion criterion. Document that its thresholds were selected after observing the data.
> - Treat A/B curves as scenarios unless further validation supports their use as forecasting evidence.
> - Do not enforce monotonicity by default.
> - Record the extract-date discrepancy and acceptable business uncertainty as unresolved external requirements. Continue research without inventing answers.
>
> **2. Research objective**
>
> Determine which segment-horizon estimates are identifiable, statistically defensible and sufficiently supported by the available evidence.
>
> Follow the established methodology:
>
> Observation → Data Generating Process → Hypothesis → Mathematical Implication → Model Design → Falsification.
>
> Do not optimize predictive performance at the expense of estimand consistency, uncertainty calibration or unsupported assumptions.
>
> **3. Model development**
>
> Investigate the following evidence-driven model families. Prioritize them by expected information gain, feasibility and relevance to the findings.
>
> - **Baselines:** production trend, flat continuation, observed raw means and paired increments.
> - **Growth mechanisms:** linear, damped and nonlinear growth models motivated by declining value-change activity.
> - **DGP-based models:** where identifiable, decompose expected increments into the probability of value change and expected value conditional on change. Investigate persistent user heterogeneity and early contribution patterns without interpreting value changes as true retention.
> - **Cohort-aware estimation:** investigate whether fixed-cohort or cohort-adjusted estimators improve generalization under observed cohort differences. Preserve the target population and estimand.
> - **Tail-aware estimation:** investigate estimator stability, signed heavy tails, extreme-user influence and the bias-variance trade-off. Use robust estimators as sensitivity analyses unless their ability to estimate the original mean is established.
> - **Cross-market transfer:** test whether market-level growth differences can be separated from segment-level patterns. Investigate constrained borrowing only where supported by validation.
>
> Do not implement every candidate merely because it is listed. Each experiment must address a specific unresolved hypothesis and have a plausible mathematical justification.
>
> **4. Establish the validation framework before candidate comparison**
>
> Build a reusable backtesting script and executable acceptance suite.
>
> Include:
>
> - Historical pseudo-snapshots of Market C using only information available at each simulated cutoff.
> - Observation-gap and maturity-aware truncation.
> - Shortened A/B curves and bidirectional cross-market transfer tests, distinguishing observed values from previously extrapolated values.
> - Older-versus-newer cohort validation at equivalent user ages.
> - Extreme-user influence tests, including leave-one-out and plausible tail stress scenarios.
> - Synthetic experiments with known population means where empirical ground truth is unavailable.
> - Uncertainty calibration and empirical interval coverage where measurable.
> - Data leakage checks, reproducibility checks and validation of the evaluation harness itself.
>
> Prevent look-ahead bias, repeated holdout tuning and comparisons between incompatible estimands.
>
> Freeze evaluation rules before comparing candidate models. Explicitly distinguish previously inspected data from genuinely untouched validation data.
>
> Evaluate predictive error, signed bias, robustness, uncertainty calibration, assumption sensitivity and performance relative to simple baselines. Use metrics appropriate for signed and near-zero net values.
>
> **5. Autonomous research iterations**
>
> Coordinate independent agents as needed for:
>
> - Data generating process and hypothesis development.
> - Mathematical modeling and implementation.
> - Independent validation.
> - Red-team analysis and falsification.
> - Targeted literature research.
>
> For each iteration:
>
> 1. Identify the most consequential unresolved research question.
> 2. State the supporting evidence, competing hypotheses and mathematical implications.
> 3. Define the experiment and falsification criteria before execution.
> 4. Implement the minimum necessary experiment.
> 5. Evaluate against the frozen validation framework.
> 6. Record evidence → hypothesis → change → result → decision.
> 7. Update the research state and reprioritize the remaining questions.
>
> Provide each agent with relevant evidence, permitted data, validation requirements and expected outputs. Avoid duplicated research and unnecessary agent invocation.
>
> Continue for up to 12 iterations, but stop earlier when acceptance criteria are met, meaningful improvement stagnates, remaining hypotheses cannot be resolved with the available data, or further experimentation would compromise validation integrity.
>
> **6. Model adoption and uncertainty**
>
> Adopt a candidate only when its validation results, assumptions and uncertainty justify its use over a simpler baseline.
>
> For every segment and forecast horizon, classify the result as:
>
> - Observed estimate.
> - Validated extrapolation.
> - Conditional scenario.
> - Unsupported estimate.
>
> Do not promote a scenario to a validated forecast solely because it produces a complete or plausible curve.
>
> Separate sampling uncertainty, tail sensitivity, model uncertainty, cohort shift and cross-market transfer uncertainty.
>
> Where interval calibration cannot be established, explicitly label the uncertainty limitation. Do not claim nominal confidence coverage without supporting evidence.
>
> Because the acceptable business uncertainty threshold is unknown, present a sensitivity analysis showing how different thresholds affect forecast coverage rather than choosing a business threshold arbitrarily.
>
> **7. Deliverables and research review**
>
> Produce:
>
> - Reproducible modeling and validation notebook.
> - Independent backtesting script.
> - Executable acceptance suite.
> - Candidate model comparison and segment-horizon reliability map.
> - Recommended estimates, scenarios and unsupported regions.
> - Updated note.md, PROTOCOL.md and AI prompt record.
> - Experiment history, including rejected models and negative findings.
>
> For every agent and iteration, document what evidence motivated the investigation, what changed, why it changed and what the result implies.
>
> Finally, explain the results using the Feynman technique:
>
> - What have we learned about the data generating process?
> - Which mathematical assumptions are supported or falsified?
> - Why does each recommended model make sense?
> - How much does each model improve over the baseline?
> - Which patterns are transferable across markets?
> - Which assignment requirements have been satisfied?
> - Which limitations require additional data rather than additional modeling?
>
> Stop at the model review checkpoint before integrating the final recommendation into the production deliverable.

**Delegation:** two new agents that had not seen the earlier conversation. Their prompts, written by the lead AI:

### Independent backtest reimplementation

> You are the independent validator for a customer-value (VTD) forecasting study in <project>. Reimplement the backtest from this specification, then compare with the lead's numbers. Work directly; do not delegate.
>
> Independence rule: do NOT open research/validation.py, research/models.py, research/backtest.py, research/synthetic.py, research/harness_check.py, tests/ or anything in results/ until your own numbers are saved to disk. You may read docs/ASSIGNMENT_BRIEF.md, docs/DATA_DICTIONARY.md and PROTOCOL.md section 10. Do not read experiments.md first.
>
> Data: data/market_c_user_level.parquet (user_id, segment like "segment_aurora", days_observed, vtd_d7 ... vtd_d360 at 17 horizons 7,14,20,30,40,50,60,90,120,150,180,210,240,270,300,330,360) and data/markets_ab_reference_curves.parquet (market, segment, horizon_days, ftd_count, vtd, value_type).
>
> Specification:
> 1. "Settled" at horizon h with the snapshot moved back k days: days_observed - k - 13 >= h. k = 0 is today. Cutoffs k = 30, 60, 90, 120. Segments aurora, borealis, cobalt, dune.
> 2. Base horizon b at a cutoff: the last horizon of the unbroken run, starting at D7, with at least 500 settled users at that cutoff. Skip the cutoff if that run has fewer than 4 horizons.
> 3. Target horizons h: later than b, with at least 500 users settled at h today.
> 4. Truth: mean of V(h) - V(b) over users settled at h today.
> 5. Using only users settled at the cutoff: raw mean per horizon; paired increment into each horizon = mean of V(next) - V(previous) over users settled at the next horizon; activity = share of those users whose value changed.
> 6. Predicted growth beyond b: flat = 0. Power models: daily growth c*t^-beta, with c set so the modelled growth from D7 to b equals the sum of paired increments from D7 to b; linear beta 0, sqrt 0.5, log 1. Activity model: the same with beta estimated by unweighted least squares pooled over the four segments, log(activity) = segment intercept - beta*log(interval midpoint) + gamma*log(interval length), using intervals up to each segment's base with at least 200 users settled at the interval's end, clipped to 0-2. Production: running maximum of raw means up to b, ordinary least squares on days, floor at 0, running maximum again (including the last fitted-range value), over every horizon from b+1 up to the last target; its predicted growth is that level minus the raw mean at b.
> 7. Error = predicted minus truth. Truth standard error: bootstrap over the segment's users (1,000 resamples; your own seed). Loss: squared error / squared truth standard error, averaged over cells within segment, then over segments.
>
> Do:
> a. Compute every cell's truth, prediction and error for flat, production, linear, sqrt, log and activity, plus official counts (days_observed >= n) for all 8 segments and 17 horizons. Save these before comparing.
> b. Then open results/e1_cells.csv and results/e1_summary.csv and compare. Report the largest absolute difference per model. Point estimates should agree to about 1e-6; losses only approximately, because seeds differ.
> c. Read the lead's code and audit it for: look-ahead, off-by-one errors, mismatched estimands, bootstrap mistakes (in particular the basic interval in compare()), and any departure from PROTOCOL.md section 10 or the RULES dictionary. Run the test suite and say what it fails to cover.
> d. Check independently that the production rule reproduces all 25 extrapolated A/B cells within 0.02, using only observed cells with at least 500 FTDs.
> e. Compute level errors as a secondary view: predicted level = raw mean at b at the cutoff + predicted growth, against today's raw mean of settled users at h. Say whether the ranking of models changes.
>
> Rules: write only research/independent_check.py and results/independent_*.csv; scratch files go in <scratch>/validator/. Do not edit other files, use git, install packages or publish anything. Run Python with `uv run python` from the project root. Keep each script under about a minute and use at most 3 processes. Seed everything.
>
> Final reply, concise: agreement table, confirmed defects with file:line and their effect on conclusions, test gaps, the level-error ranking, and anything you could not check. Separate confirmed defects from suspicions.

### Red-team the model conclusions

> You are the red-team analyst for a customer-value (VTD) forecasting study in <project>. Try to break the lead's conclusions with evidence. Work directly; do not delegate.
>
> Read: docs/ASSIGNMENT_BRIEF.md, docs/DATA_DICTIONARY.md, OBJECTIVE.md, PROTOCOL.md (section 10 governs), note.md, experiments.md, research/validation.py, research/models.py, research/backtest.py, research/synthetic.py, research/harness_check.py and the tables in results/. The evaluation rules were frozen in git before candidates ran, so do not propose retuning them to obtain a winner.
>
> Provisional conclusions to attack:
> 1. No growth model earns adoption over a flat continuation, so no cell is a validated extrapolation.
> 2. The production straight line overshoots (mean error about +22 VTD) and is falsified by its signed error in aurora and cobalt. The linear model fails in the same two segments.
> 3. Flat is falsified in aurora (mean error -6.2, interval -11.1 to -2.2), so growth there is real but slower than a straight line. Slowing shapes (sqrt, log, activity) survive everywhere, but the data can't separate them.
> 4. A/B curves have no common shape: Market A slows and Market B is close to straight, so growth shape looks market-specific (results/e2_ab.csv).
> 5. Later growth comes from the 29-38% of users whose value changed between D7 and D30; the rest gain almost nothing from D30 to D120 (e3_groups). Value per active user is not constant in dune (e3_size), which contradicts the activity model's key assumption there.
> 6. Cohort-aware estimators are not proven better than the mature mean for newer users (e4).
> 7. Market steepness from other segments beats direct transfer, but a target-market average that ignores segment does about as well, so segment-level transfer is unproven (e6).
> 8. The adoption decision is the same for lags of 0, 10, 13, 16 and 20 days (e7).
> 9. Intervals are not calibrated: 80% forecast intervals cover 43-76% of backtest cells (e8) and fall short in some synthetic settings (harness_check.csv).
> 10. Planned classes: observed where official and settled counts both reach 500; conditional scenario up to 120 days beyond the base, or where a supported A/B cell exists; unsupported otherwise. Grove and harbor are unsupported.
>
> For each, look for the strongest counter-evidence or alternative explanation, and run a small test where one can decide it. In particular check:
> - whether one user, one segment or overlapping cells drives each result, given that the 37 cells share users;
> - whether production is judged unfairly by the growth target (level versus growth), or because it was fitted on settled rather than official users;
> - whether "flat not beaten" reflects missing growth or missing power, given how heavy the real tails are compared with the synthetic ones;
> - whether bootstrap intervals can support the word "falsified" at all, with a fairer wording if not;
> - whether the basic bootstrap interval for loss differences behaves sensibly;
> - whether conditioning on activity before D30 creates selection or regression-to-the-mean effects in conclusion 5;
> - whether E6's two directions are independent tests;
> - whether A/B smoothing could explain conclusion 4;
> - whether rule changes made during synthetic calibration could favour an outcome;
> - whether any class is too generous or too strict.
>
> Rules: write only research/redteam.py and research/redteam_findings.md; scratch files go in <scratch>/redteam/. Do not edit other files, use git, install packages or publish anything. Run Python from the project root with `uv run python`. Keep each script under about a minute and use at most 3 processes. Seed everything. Never remove users from an estimate except as a stated sensitivity.
>
> In redteam_findings.md give, per conclusion: verdict (stands / stands with changed wording / fails / undecided), evidence with numbers, and what would settle it. Mark exploratory tests as post hoc.
>
> Final reply, concise: verdict table, the 3-5 most consequential challenges with numbers, exact wording changes you recommend, and what you could not test.

**Output used:** `research/validation.py`, `models.py`, `backtest.py`, `synthetic.py`, `harness_check.py`, `classify.py`, `tests/`, `results/`, `experiments.md`, `notebooks/modeling.ipynb`.

**Checks**
- Evaluation rules were calibrated on synthetic data and committed before any candidate ran on Market C.
- The backtest was rebuilt independently from the written spec; all 222 errors matched.
- Eight deliberate faults were put into the decision code; the extended test suite catches all eight.
- The lead reran the red-team's main simulation and confirmed its user_04812 and interval results separately.

**Corrected**
- The word "falsified", the claim that Market A slows while Market B is straight, and the ranking of flat over log.
- The published adoption rate, the scenario lead limit and the gaps in the tests.

## 4. Decision review (2026-12-19)

**Prompt**

> Act as the lead researcher and conduct a targeted, assignment-aligned decision review before finalizing the recommendations.
>
> Read ASSIGNMENT_BRIEF.md, DATA_DICTIONARY.md, OBJECTIVE.md, PROTOCOL.md, experiments.md, the existing notebooks and results/reliability_map.csv.
>
> Treat the assignment brief and data dictionary as the authoritative requirements.
>
> The objective is not to find the most sophisticated model or force every forecast to pass strict statistical validation. It is to produce the simplest defensible and practically useful Market C VTD recommendation for each segment and horizon.
>
> Build on existing research. Do not restart general model optimization or repeat completed experiments.
>
> **1. Assignment compliance and data correctness**
>
> Audit the existing results against every assignment requirement.
>
> - Calculate official observed VTD and FTD counts using days_observed >= horizon_days.
> - Apply the assignment's 500-FTD threshold when reporting official sample support.
> - Preserve negative VTD values.
> - Treat the additional 13-day settled rule as an unconfirmed data-quality assumption, not a replacement for the official maturity definition.
> - Present both official and adjusted results where they differ.
> - Quantify how maturity assumptions affect the recommendation, particularly for aurora D180 and cobalt D150.
>
> Verify that all eight segments and 17 horizons are represented.
>
> **2. Reassess recommendation criteria**
>
> Preserve the existing frozen validation results and rejected-model decisions.
>
> Distinguish statistical validation from practical defensibility. A model that has not demonstrated predictive superiority may still provide a conditional planning estimate if its assumptions, evidence and limitations justify that use.
>
> For every segment-horizon cell, distinguish:
>
> - Official observed value.
> - Sample support and data-quality concerns.
> - Recommended value, if defensible.
> - Estimation method and evidence source.
> - Confidence limitations and fragility.
> - Conditional scenarios.
> - Reason for leaving the recommendation unavailable.
>
> Do not describe a conditional recommendation as a validated forecast.
>
> Do not force estimates for unsupported horizons or invent a business uncertainty threshold.
>
> **3. Coordinate three targeted research agents**
>
> Agent A — Data correctness and assignment audit
>
> Independently verify maturity calculations, FTD thresholds, extreme-value treatment and compliance with all six analytical requirements.
>
> Identify discrepancies between the current protocol and the assignment.
>
> Verify that the official results and adjusted sensitivity results remain clearly separated.
>
> Agent B — Segment-level recommendation and mature-market evidence
>
> Reassess whether Market A and B provide useful evidence for each unsupported Market C horizon.
>
> Distinguish supported observed reference values from production-extrapolated values.
>
> Evaluate whether existing Market C history, flat continuation, damped growth, mature-market references or a combination can justify a conditional recommendation.
>
> Consider absolute increments, early-to-late development patterns and anchored reference curves where mathematically appropriate.
>
> Compare these against existing findings and simple baselines. Do not introduce unnecessary model complexity.
>
> Pay particular attention to ember and fjord, where mature-market references exist but Market C sample support is insufficient.
>
> Agent C — Statistical reliability and decision challenge
>
> Investigate whether extreme-value sensitivity, cohort differences, uncertainty or weak validation materially change the proposed recommendations.
>
> Consider mean-preserving variance reduction or early-trajectory decomposition only if the available data supports the required assumptions and the result could change a segment-level decision.
>
> Challenge unsupported extrapolation and overly conservative rejection of useful evidence.
>
> Preserve the original expected net value estimand.
>
> Clearly distinguish findings supported by the data from assumptions that cannot be verified.
>
> **4. Targeted experiments only**
>
> Before any additional experiment, identify:
>
> - The unresolved assignment-related decision.
> - Existing supporting and conflicting evidence.
> - The proposed mathematical or statistical method.
> - The assumptions required.
> - The falsification criterion.
> - How the result could change the recommendation.
>
> Use only the supplied data. Do not introduce external market knowledge, behavioural assumptions or external datasets.
>
> Use existing backtesting tools where appropriate.
>
> Run no more than three additional experiments, and only when they can materially improve correctness, recommendation quality or practical usefulness.
>
> Treat additional Market C testing as post-hoc. Do not weaken frozen adoption rules to make previously rejected models pass.
>
> Stop early if no additional experiment can meaningfully improve the assignment deliverables.
>
> **5. Produce a segment-level decision matrix**
>
> For each of the eight segments, explain:
>
> - What can be estimated directly from Market C.
> - Where historical support ends.
> - Whether mature-market references provide useful evidence.
> - Which extrapolation assumptions are defensible, if any.
> - Which values should be recommended, shown only as scenarios or left unavailable.
> - What risks could materially change the recommendation.
>
> Produce a recommendation table covering all 136 segment-horizon cells, including evidence sources and reasons for unavailable values.
>
> Preserve the production framework as a baseline, and explain any justified departure from its monotonicity, linear extrapolation and non-negative forecast constraints.
>
> Where business error tolerance is unknown, show sensitivity to several illustrative tolerances without selecting one on behalf of the business.
>
> **6. Research review and handoff**
>
> Update experiments.md, note.md, the research protocol and the AI prompt record.
>
> Explain the findings using the Feynman technique, focusing on:
>
> - What the data supports.
> - Why each recommended approach is appropriate.
> - What mathematical assumptions are required.
> - How extreme values and maturity affect the results.
> - What mature markets can and cannot tell us.
> - Why additional model complexity is or is not justified.
>
> Provide an assignment compliance checklist and a concise list of remaining decisions requiring human judgement.
>
> Stop at the recommendation review checkpoint. Do not finalize the submission until the recommendations have been reviewed.

**Delegation:** three new agents. Their prompts, written by the lead AI:

### Agent A: assignment and data audit

> You are Agent A, an independent auditor. Project: <project>, a take-home assignment on cumulative Value to Date (VTD) curves for a new market. Work directly; do not delegate.
>
> docs/ASSIGNMENT_BRIEF.md and docs/DATA_DICTIONARY.md are the authority. Where the project's own rules differ, the brief wins.
>
> Step 1, before opening any project code or results: from the brief, the dictionary and data/*.parquet only, compute for all 8 segments and 17 horizons (136 cells) the official FTD count (days_observed >= n), the official mean VTD, whether the count reaches 500, the negative-value count, and the mean without the single user furthest from the mean. Save to results/audit_official.csv. Also re-derive the production-style curve for Market C exactly as the brief's five numbered steps describe, on official values, and save it to results/audit_production.csv with each step's result. State any step the brief leaves ambiguous (for example maximum-so-far versus isotonic regression) and how much the choice matters. Check your reading of the steps by reproducing the 25 extrapolated Market A/B cells from supported observed cells.
>
> Step 2: read OBJECTIVE.md, PROTOCOL.md, note.md, experiments.md, AGENTS.md, results/reliability_map.csv and research/classify.py. Compare your numbers with official_n and official_mean.
>
> Step 3: audit and report:
> a. Each of the six numbered analysis requirements under "Your task", each expected deliverable and each assessment criterion in the brief: met, partly met or not met, with file evidence.
> b. Every place where the project's protocol departs from the brief. In particular, the project adds a 13-day "settled" rule (days_observed >= n + 13) because recorded values appear to stop about 13 days before the snapshot. The cause is unconfirmed. Say where settled values are presented as if they were official, where official values are hidden or relegated, and which cells change support status.
> c. Whether extremes are ever removed from a recommended value, and whether negative values are preserved.
> d. Whether all 136 cells are present once, and whether any A/B value labelled "observed" with fewer than 500 FTDs, or any "extrapolated" value, is used as evidence.
> e. Errors or overstatements in note.md, experiments.md and the notebooks' text, checked against the CSVs. Verify at least 25 specific numbers.
>
> Rules: write only research/audit_a.py, research/audit_a_findings.md, results/audit_official.csv and results/audit_production.csv. Scratch work goes in <scratch>/agentA/. Do not edit other files, use git, install packages, publish anything, or run new modelling experiments. Run Python from the project root with `uv run python`; keep scripts under a minute.
>
> Final reply, concise: agreement with the existing official numbers; compliance table; numbered discrepancies with file:line and consequence, confirmed ones separate from suspicions; the production-style baseline for the four segments that have enough history; anything you could not check.

### Agent B: segment recommendations and references

> You are Agent B. Project: <project>, a take-home assignment on cumulative Value to Date (VTD) curves for Market C through D360, with Markets A and B as mature references. Work directly; do not delegate.
>
> Read docs/ASSIGNMENT_BRIEF.md and docs/DATA_DICTIONARY.md first; they are the authority. Then read PROTOCOL.md section 10, note.md, experiments.md (especially the last section, "Decision review"), research/validation.py, models.py, backtest.py, classify.py and results/.
>
> Question: for each Market C segment and unsupported horizon, is there a simple, defensible and useful conditional planning value, and do A and B provide real evidence for it? "Conditional" means it rests on a stated assumption. It is never a validated forecast. No growth model passed the project's frozen adoption rules; that stays true, and you must not weaken those rules.
>
> Run exactly the two registered experiments, X1 and X2, as written in experiments.md. Run no others.
> - X1: use research/validation.py's run() cells, targets and truth (settled basis). Add anchored reference growth as extra predictors: A, B and their average, as VTD increments ref(h) - ref(b) and as proportional growth level_b * (ref(h)/ref(b) - 1) when the level is positive. Use only A/B cells with value_type observed and ftd_count >= 500 at both horizons. Compare with flat, log, linear and production on exactly the same cells, per segment: RMSE, mean error, number of cells, and the same without user_04812. Say how few independent cases there are.
> - X2: official Market C means for ember and fjord (days_observed >= n, at least 100 users) against A and B, with user-bootstrap 90% intervals for the difference and one-user sensitivity. Say whether the comparison is informative or just too noisy to contradict anything.
>
> Also, by reading and arithmetic rather than new experiments:
> - Make a table of every A/B reference value for the eight segments: supported observed, observed under 500 FTDs, production-extrapolated, or missing.
> - For each segment, judge Market C history, flat continuation, damped growth (log, sqrt), the straight line, anchored references, and a simple combination. Weigh absolute increments against proportional growth, given near-zero or negative levels.
> - Consider anchoring to the official mean at the last official horizon (aurora D180, borealis D150, cobalt D150, dune D210), not only the settled one, and show how much the anchor matters relative to the growth assumption.
> - Ember and fjord: compare three options (value from A and B with a range, anchored on Market C's own early mean, or blank). Note fjord's reference jump from 67.96 at D330 to 147.19 at D360.
> - Grove and harbor: confirm whether anything is defensible. Harbor has a supported Market B curve to D270 but only 19 Market C users.
>
> Then propose, for every unsupported cell, one of: conditional recommendation (value, range, assumption), scenario only, or unavailable (reason). Prefer the simplest choice and say what would make you wrong. Do not invent a tolerance for error.
>
> Rules: use only the supplied data, with no outside market knowledge. Keep the estimand as the raw mean VTD per user; never drop users except as a labelled sensitivity. Write only research/agent_b.py, research/agent_b_findings.md, results/x1_anchored.csv, results/x2_small_segments.csv and results/agent_b_proposals.csv. Scratch work goes in <scratch>/agentB/. Do not edit other files, use git, install packages or publish anything. Seed everything, run from the project root with `uv run python`, and keep each script under a minute with at most 3 processes.
>
> Final reply, concise: X1 and X2 results against their falsification criteria, the segment-by-segment proposal with numbers at key horizons, the strongest argument against your own proposal, and what you could not determine.

### Agent C: reliability and decision challenge

> You are Agent C, the decision challenger. Project: <project>, a take-home assignment on cumulative Value to Date (VTD) curves for Market C. Work directly; do not delegate.
>
> Read docs/ASSIGNMENT_BRIEF.md and docs/DATA_DICTIONARY.md first; they are the authority. Then read PROTOCOL.md section 10, note.md, experiments.md (especially the last section, "Decision review"), research/redteam_findings.md, research/classify.py and results/.
>
> Question: do extremes, cohort differences, uncertainty or weak validation materially change what should be recommended? Challenge in both directions: extrapolation that isn't supported, and useful evidence rejected too strictly.
>
> Run exactly one registered experiment, X3, as written in experiments.md. Background: recorded values seem to stop about 13 days before the date days_observed counts to. The project therefore uses "settled" users (days_observed >= n + 13) for its estimates, although the assignment defines maturity as days_observed >= n. For all 43 cells with at least 500 official users:
> - bound the growth missing because of the lag: share of unsettled users, times at most 13 days, times daily growth, estimated from paired changes of settled users over the interval ending at that horizon, with an upper bound from the bootstrap;
> - separate it from the composition effect, meaning which users are in the cell;
> - for aurora D180 (615 official, 106 settled) and cobalt D150 (643 official, 491 settled), say exactly which users drive the difference between official and settled means, how many days each extreme user is short, and whether leaving them out is justified;
> - conclude whether official means or settled means are the better headline, and for which cells.
>
> Also, by argument and arithmetic on existing results rather than new experiments:
> - For each of aurora, borealis, cobalt and dune, say whether the official curve can be recommended as it stands, and how a user should treat borealis from D60 and cobalt from D120, where a few users make the mean negative. The brief says not to remove extremes automatically, to quantify their effect, and that blanks are acceptable.
> - Assess whether summing paired increments, or starting from each user's early trajectory, would be a mean-preserving way to reduce variance here, what it needs to be true (cohort exchangeability), and whether it would change any decision. Existing tests: E4 in experiments.md and results/e4_cohort.csv. Recommend it only if the assumption is defensible.
> - Assess the production framework's three constraints (running maximum, straight line, floor at zero) on Market C. For each, give the size of its effect per segment and whether to depart from it.
> - Judge whether the 120-day or tested-lead cap, the fragility rule, or the "no validated extrapolation" label is too strict or too loose for a conditional planning value.
> - List what the data supports, and separately what is assumed and cannot be checked.
>
> Rules: use only the supplied data. Keep the estimand as the raw mean VTD per user; no user leaves an estimate except as a labelled sensitivity. Do not weaken the frozen adoption rules or run additional model comparisons. Write only research/agent_c.py, research/agent_c_findings.md and results/x3_lag_effect.csv. Scratch work goes in <scratch>/agentC/. Do not edit other files, use git, install packages or publish anything. Seed everything, run from the project root with `uv run python`, and keep each script under a minute with at most 3 processes.
>
> Final reply, concise: the X3 result against its falsification criterion with numbers, the decisions that should change and those that should not, the strongest counter-argument to each, and what cannot be checked.

**Output used:** `research/recommend.py`, `tests/test_recommendation.py`, `results/recommendation.csv`, `notebooks/decision_review.ipynb`, and the agents' scripts and findings.

**Checks**
- Agents A and C separately concluded that official means should lead. The lead confirmed the counts, means and one-user effects from the raw file.
- The lead recomputed X1 for aurora, borealis and dune by another route; the errors match.
- A test corrupts every ineligible Market C value and every unsupported A/B value, and confirms that nothing changes.

**Corrected**
- The lead's earlier advice to keep aurora D180 and cobalt D150 as scenarios.
- Log errors that had been reported as percentages, and two overstated claims.
- Agent B's use of Market A's growth for aurora and dune, replaced by Market C's own slowing growth.

## 5. Behavioural investigation and final deliverables (2026-12-19)

**Prompt**

> Act as the lead researcher and finalize the assignment after a targeted behavioural feature investigation and decision-quality audit.
>
> Read ASSIGNMENT_BRIEF.md, DATA_DICTIONARY.md, OBJECTIVE.md, PROTOCOL.md, experiments.md, the existing notebooks and results/recommendation.csv.
>
> The existing analytical work is substantially complete. Preserve the established findings, validation framework and recommendation decisions as the baseline.
>
> Do not restart general model optimization.
>
> ## 1. Investigate behavioural heterogeneity and potential data generating mechanisms
>
> Consider the following researcher-provided domain hypotheses:
>
> - Users with larger betting volumes may exhibit different value trajectories from users who play with smaller amounts.
> - Some users may participate continuously, while others may contribute through infrequent, high-magnitude events.
> - Positive and negative extreme values may arise from different behavioural or settlement mechanisms.
> - High-value users may have different contribution patterns, activity persistence or platform interactions.
> - User composition may explain some observed differences between acquisition segments and cohorts.
>
> Treat these as competing hypotheses, not established facts.
>
> The supplied data contains cumulative VTD trajectories rather than actual betting, deposit, withdrawal, login or transaction records.
>
> Do not claim that VTD magnitude identifies betting volume, that negative VTD identifies cash-out behaviour, or that non-zero VTD changes directly measure engagement.
>
> Use only the supplied data.
>
> Follow the research methodology:
>
> Observation → Data Generating Process → Hypothesis → Mathematical Implication → Feature Design → Falsification → Feasibility → Model Adoption.
>
> ## 2. Coordinate three targeted research agents
>
> **Agent A — Behavioural feature discovery**
>
> Investigate whether user-level VTD trajectories contain meaningful information about heterogeneous contribution patterns.
>
> Explore features including:
>
> - Early absolute VTD and incremental VTD magnitude.
> - Maximum absolute changes and concentration of contributions.
> - Frequency, persistence and recency of non-zero value changes.
> - Positive and negative increments.
> - Sign reversals and volatility.
> - Early growth rates and growth deceleration.
> - Differences between cohorts and acquisition segments.
>
> Account for irregular observation intervals, maturity and incomplete observations.
>
> Investigate whether early-observable characteristics predict later contribution magnitude, direction, persistence or extreme outcomes.
>
> Distinguish observable trajectory patterns from unverified real-world behaviour.
>
> **Agent B — Mathematical modeling and estimation**
>
> Investigate whether behavioural features could improve population mean estimation or conditional forecasting.
>
> Consider:
>
> - Stratified population mean estimation.
> - Conditional expectation and mixture decomposition.
> - Positive-tail, negative-tail and body decomposition.
> - Value-change probability and conditional value magnitude.
> - Control variates and mean-preserving variance reduction.
> - Cohort composition adjustment.
>
> Start with the simplest mathematically justified formulation.
>
> Preserve the original expected net VTD estimand.
>
> Do not automatically remove extreme users, assume discrete user types exist, or introduce complex clustering or machine learning models without evidence of additional predictive value.
>
> Determine whether the proposed features provide information beyond early VTD levels and the previously tested early-activity split.
>
> **Agent C — Independent validation and feasibility**
>
> Challenge the findings and proposed modeling factors.
>
> Evaluate:
>
> - Whether features are available at the simulated prediction cutoff.
> - Whether predictive groups are defined using future outcomes.
> - Whether findings remain consistent across cohorts and segments.
> - Whether extreme users dominate the apparent relationships.
> - Whether proposed methods preserve the estimand.
> - Whether stratification reduces or increases estimation variance.
> - Whether findings provide additional predictive information beyond simple baselines.
> - Whether the available sample sizes support the proposed methods.
>
> Use existing validation tools and synthetic experiments where appropriate.
>
> Treat all additional Market C analyses as retrospective. Do not claim new independent validation from previously inspected data.
>
> ## 3. Feature and model feasibility assessment
>
> Before implementing a new model, consolidate the agents' findings into a feature feasibility matrix containing:
>
> - Feature or proposed factor.
> - Observable data and supporting evidence.
> - Proposed data generating mechanism.
> - Competing explanations.
> - Mathematical implications.
> - Feature availability at prediction time.
> - Incremental predictive value.
> - Statistical reliability.
> - Required assumptions.
> - Potential impact on the existing recommendation.
> - Computational and implementation cost.
>
> Classify each factor as:
>
> - Suitable for model integration.
> - Suitable for estimator improvement.
> - Suitable for explanatory analysis only.
> - Suitable for sensitivity or scenario analysis.
> - Unsupported by the available data.
>
> Cross-reference experiments.md to avoid repeating existing experiments.
>
> Prioritize features that could reduce heavy-tail uncertainty, improve estimation of the starting level or explain meaningful cohort differences.
>
> ## 4. Selective model integration
>
> Run at most three additional targeted experiments, and only when the feasibility assessment indicates that they could materially improve an existing decision.
>
> Test hypotheses before fitting complex models.
>
> Compare any candidate method against the existing empirical mean, paired-increment, flat and logarithmic baselines where applicable.
>
> Evaluate:
>
> - Predictive error and signed bias.
> - Population mean estimation stability.
> - Sensitivity to influential users.
> - Incremental predictive information.
> - Cohort generalization.
> - Uncertainty and assumption sensitivity.
> - Interpretability and complexity.
>
> Preserve the existing frozen adoption rules.
>
> Do not lower validation standards to make new behavioural models pass.
>
> Do not promote retrospective improvements to validated forecasts without sufficient evidence.
>
> If a factor is explanatory but not sufficiently predictive, incorporate it into the exploratory analysis and model interpretation rather than the forecasting model.
>
> If no proposed factor provides useful additional information, retain the existing recommendations and document the negative findings.
>
> Stop early when remaining limitations require unavailable transaction, betting, activity or cash-out data.
>
> ## 5. Final decision-quality audit
>
> Resolve the remaining recommendation issues:
>
> - Preserve the official maturity rule and 500-FTD support threshold.
> - Separate historical observations from forward-looking planning estimates.
> - Treat Ember D7–D60 as low-support historical observations rather than conditional forecasts.
> - Do not equate coverage of existing users with generalizability to future cohorts.
> - Preserve all official observed values and communicate material fragility.
> - Reassess Dune D360 because its forecast lead exceeds the longest tested lead.
> - Preserve conditional logarithmic estimates only where their evidence and assumptions justify practical use.
> - Distinguish bootstrap intervals, sensitivity ranges and scenario ranges.
> - Do not invent business error tolerances.
> - Do not force unsupported estimates.
>
> Update recommendations only where the additional behavioural research materially changes their justification.
>
> ## 6. Finalize the analytical explanation
>
> Explain the final framework through:
>
> Observation → Data Generating Process → Mathematical Principle → Validation → Recommendation.
>
> Cover:
>
> - Horizon maturity and empirical mean estimation.
> - Extreme-value influence and population heterogeneity.
> - Behavioural trajectory features and their limitations.
> - Fixed-cohort and paired-increment analysis.
> - Any justified behavioural or mean-preserving estimation method.
> - Conditional growth extrapolation.
> - Mature-market evidence and transfer limitations.
> - Uncertainty and abstention decisions.
>
> Clearly distinguish:
>
> - Directly observed facts.
> - Statistically supported relationships.
> - Plausible behavioural hypotheses.
> - Unverified assumptions.
> - Rejected hypotheses.
> - Practical business judgement.
>
> Use the Feynman technique to explain why each adopted method works, what information it uses and why other methods were rejected.
>
> ## 7. Produce the final assignment deliverables
>
> Create a clean, reproducible final notebook organized around the assignment's six analytical requirements.
>
> Include:
>
> - Data understanding and quality checks.
> - Behavioural feature exploration and relevant visualizations.
> - Mathematical implications of observed patterns.
> - Production baseline and candidate comparisons.
> - Extreme-value analysis.
> - Mature-market evidence.
> - Final recommendation table for all 136 segment-horizon cells.
>
> Keep detailed rejected experiments and supplementary investigations outside the main analytical narrative.
>
> Write a concise two-page summary covering the recommended approach by segment, important behavioural findings, risks, assumptions and limitations.
>
> Finalize the AI prompt record and document each agent's research question, method, evidence, findings and decisions in note.md and experiments.md.
>
> ## 8. Final verification
>
> - Verify consistency across all 136 cells, the notebook, CSV and written summary.
> - Run the final notebook from a clean environment.
> - Execute existing acceptance and reproducibility checks.
> - Confirm all six analytical requirements and three deliverables are satisfied.
> - Disclose retrospective decisions and unresolved limitations.
> - Preserve the original experiment history.
> - Commit the final work locally without publishing assignment data externally.
>
> Finally, report:
>
> 1. Which behavioural hypotheses were supported, contradicted or unidentifiable.
> 2. Which features provided additional predictive or explanatory information.
> 3. Which factors were integrated into the model and why.
> 4. Whether the research materially improved estimation, uncertainty or recommendations.
> 5. What additional data would be needed to distinguish actual betting, engagement and cash-out mechanisms.
> 6. Whether every assignment requirement has been satisfied.
>
> Stop when the assignment deliverables are complete.

**Delegation:** three new agents; C started after A and B reported. Their prompts, written by the lead AI:

### Agent A: behavioural feature discovery

> You are the behavioural feature researcher on <project>, a take-home assignment on cumulative Value to Date (VTD) curves for Market C. Work directly; do not delegate.
>
> Read docs/ASSIGNMENT_BRIEF.md, docs/DATA_DICTIONARY.md, AGENTS.md, PROTOCOL.md sections 1-3 and 11, and experiments.md (all of it, so you don't repeat E3 or E4; the last section holds your hypotheses B1-B5 and the rules). Reuse research/common.py and research/validation.py.
>
> Question: do user-level VTD trajectories contain meaningful, early-observable information about different contribution patterns?
>
> Data: 8 acquisition segments, 17 horizons from D7 to D360, one cumulative net value per user per horizon, plus days_observed. Columns past a user's maturity hold carried-forward or partial values: never use them. Values seem to stop about 13 days before the date days_observed counts to, so for trajectory features use users with days_observed >= window end + 13, and repeat key results with the official rule.
>
> Use D30 as the main cutoff with outcomes D30-D120, and D60 with outcomes D60-D150 as a check. Use aurora, borealis, cobalt and dune; treat ember, fjord, grove and harbor descriptively at most.
>
> Cover, at the cutoff:
> - absolute early VTD and interval changes; largest absolute change; concentration of a user's movement in one interval (compare against chance, since few active intervals force high concentration);
> - number and share of intervals with a change, recency of the last change, persistence;
> - positive and negative changes, sign reversals, volatility;
> - early growth rate and its slowing. Intervals differ in length, so normalise rates and say what that assumes.
>
> For later outcomes report: any change, number of changing intervals, absolute movement, net movement, large gain, large loss (fix the definition of large in advance, and repeat with one alternative).
>
> For each feature answer:
> 1. Does it predict the outcome? Use simple tools: rank correlation, grouped means with bootstrap intervals, AUC.
> 2. Does it add anything beyond (a) VTD at the cutoff and (b) the split "value changed between D7 and D30"? Test within the changed group, since the split is already known.
> 3. Is it consistent in direction across the four segments and across older and newer cohorts?
> 4. Does it survive removing the 1, 5 and 10 most influential users? As sensitivity only.
> State how many feature-outcome pairs you tested and control for that (for example Holm or Benjamini-Hochberg).
>
> Then address B1-B5: supported, contradicted, or not identifiable, with the strongest competing explanation. For B2, compare with a null in which users share one change probability per interval and draw sizes from the same heavy-tailed pool. For B5, do a simple reweighting of segments and of older versus newer cohorts to a common mix of early features.
>
> Distinguish predicting the direction of net value (which matters for the mean) from predicting the size of movement (which matters for variance). Say which the features do.
>
> Never claim VTD size shows betting volume, negative VTD shows cash-out, or a change measures engagement.
>
> Rules: supplied data only. Do not fit or propose forecasting models; another agent covers estimation. No clustering or machine learning. Do not edit existing files, use git, install packages or publish anything. Write only research/behaviour_features.py, research/behaviour_findings.md and results/behaviour_*.csv. Scratch work goes in <scratch>/featA/. Seed everything; run from the project root with `uv run python`; keep each script under a minute with at most 3 processes.
>
> Final reply, concise: verdict on B1-B5 with numbers; a table of the features that carry information (outcome, effect with interval, added value beyond the known split, consistency, sensitivity to extremes); those that do not; the two or three plots most worth showing in the final notebook, with the data file for each; what could not be determined.

### Agent B: mean-preserving estimation and modelling

> You are the mathematical modelling researcher on <project>, a take-home assignment on cumulative Value to Date (VTD) curves for Market C. Work directly; do not delegate.
>
> Read docs/ASSIGNMENT_BRIEF.md, docs/DATA_DICTIONARY.md, AGENTS.md, PROTOCOL.md sections 2, 3, 10 and 11, and experiments.md (all of it, so you don't repeat E3, E4, X1-X3; the last section holds hypotheses B1-B5 and the rules). Then read research/validation.py, models.py, backtest.py (_e4 especially), recommend.py and agent_c_findings.md.
>
> Question: could behavioural features computed from user VTD trajectories improve either (1) the estimate of a segment's mean VTD at supported horizons, or (2) a conditional forecast beyond support? The estimand stays the raw mean net VTD per user, with no user removed.
>
> The main uncertainty is heavy tails: in six supported cells (borealis D60-D150, cobalt D120-D150) one user decides the sign of the mean, and dune's starting level at D210 has a 90% range about 49 wide.
>
> Start with mathematics, simplest first. For each, derive what it does to bias and variance, then check the size on the real data by arithmetic or simulation:
> 1. Stratified mean and post-stratification by early-observable groups. When the weights are the sample's own shares, show what happens to the estimate and its variance. When weights come from a larger set of users (everyone mature at D30, say), show the possible gain and the assumption needed.
> 2. Control variates and regression adjustment: mature users' later value adjusted by early value whose mean is known more precisely from all users. This is close to the paired estimator already tested in E4; state the exact relation and derive the maximum variance reduction from the correlation between early and later value. Report that correlation per segment and horizon, and with and without the top users.
> 3. Conditional expectation: E[V(h)] = sum over groups of share times conditional mean. Which term carries the variance?
> 4. Change probability times size given a change.
> 5. Body, positive tail and negative tail: E[V] = body part + p+ m+ - p- m-. Can p or m be estimated from these data? How many tail events per segment? What would borrowing tail rates across segments assume, and what would it do to the six sign-fragile cells?
> 6. Cohort composition adjustment, against what E4 already showed.
>
> Say for each whether cohort exchangeability or something weaker is needed, and whether the data support it. Then say whether any feature gives information beyond the early VTD level and the known D7-D30 change split.
>
> You are assessing feasibility, not running a model competition. Compute standard errors, correlations, variance ratios and bootstrap distributions, and use synthetic examples to check your algebra. Do not score any new estimator against held-out Market C outcomes in a backtest. Instead propose at most three registered experiments for that, each with: the decision it could change, the exact estimator, baselines (empirical mean, paired increments, flat, log), the assumption, the failure criterion, and whether there is enough data to detect a useful gain. If nothing is worth testing, say so plainly.
>
> Rules: supplied data only. Maturity: official is days_observed >= n; for trajectories use >= window end + 13 because values appear to lag about 13 days, and note any difference. Features use only values up to their cutoff. No clustering, no machine learning, no changes to the frozen adoption rules. Do not edit existing files, use git, install packages or publish anything. Write only research/behaviour_estimators.py, research/behaviour_estimators_findings.md and results/estimator_*.csv. Scratch work goes in <scratch>/featB/. Seed everything; run from the project root with `uv run python`; keep each script under a minute with at most 3 processes.
>
> Final reply, concise: for each of the six ideas, the key formula, the assumption, the measured effect on variance (numbers per segment), and whether it is worth integrating; which would change a recommendation; your proposed experiments or the reason for none; what you could not determine.

### Agent C: independent validation and feasibility

> You are the independent validator on <project>, a take-home assignment on cumulative Value to Date (VTD) curves for Market C. Work directly; do not delegate.
>
> Read docs/ASSIGNMENT_BRIEF.md, docs/DATA_DICTIONARY.md, AGENTS.md, PROTOCOL.md sections 10-11 and experiments.md (the last section registers hypotheses B1-B5 and the anti-leakage rules). Then read the two reports you must challenge: research/behaviour_findings.md (Agent A, features) and research/behaviour_estimators_findings.md (Agent B, estimation), with their scripts and results/behaviour_*.csv and results/estimator_*.csv.
>
> Their main claims:
> 1. Features known at D30 predict how often and how much value moves later (rank correlations about 0.4-0.5 among users whose value changed early), in all four large segments.
> 2. They do not reliably predict the mean net change or its direction.
> 3. Stratification, control variates, tail decomposition and mix adjustment don't merit integration; own-share stratification changes nothing.
> 4. No further experiment is worth running.
> 5. Users differ in frequency far beyond one shared chance process, but momentum explains most of it, so fixed types can't be shown.
>
> Write your own code for the checks. Don't call the agents' functions.
> a. Leakage: recompute at least four features and their headline effects from the raw file; corrupt everything after the cutoff and confirm features don't move; look for groups defined with future outcomes, including the choice of "large", windows and maturity filter.
> b. Consistency: direction and rough size by segment and by older and newer users. Do claims 1 and 2 hold in each?
> c. Extremes: does any claim depend on a few users?
> d. Estimand: confirm algebraically and numerically which of Agent B's estimators target the same mean, and which change it under cohort differences.
> e. Variance: verify three variance ratios yourself, including aurora D150 and borealis D150, and one case where the method makes variance worse.
> f. Incremental value: do a genuine out-of-sample check of claim 1 and claim 2 by training on older users and predicting newer ones (and leaving one segment out), comparing a simple feature rule against (i) the known D7-D30 split and (ii) VTD at D30. Score size of movement and mean net change separately. Keep the models to grouped means or one-variable fits. This is a check of reported findings, not a new candidate for adoption.
> g. Power: on synthetic data made from resampled real users, could claim 2 simply be a lack of power? Give the smallest difference in mean growth between feature groups that would be found 80% of the time.
> h. Feasibility: for each factor (early movement size, change count, recency, concentration, sign reversals, growth slowing, tail decomposition, control variate or paired steps, mix adjustment) give your classification: suitable for model integration; suitable for estimator improvement; explanatory only; sensitivity or scenario; unsupported by the data. Say where you disagree with the agents.
> i. One consequence to judge: following the same users step by step gives aurora 20.3 at D120 and 25.1 at D180, against official means of 31.9 and 30.7, and newer aurora users are less active. Should the recommendation change, or should this be a stated risk? The estimand is the raw mean net VTD per FTD user and the assignment defines maturity as days_observed >= n.
> j. Read research/recommend.py (updated for this phase). Check that the six statuses follow their rules, that dune D360 and ember D7-D60 are treated consistently, and that no planning estimate is presented as validated.
>
> Rules: supplied data only. All Market C results are retrospective, so never call them independent validation of a forecast. Do not change the frozen adoption rules. Never claim VTD shows betting volume, cash-out or engagement. Do not edit existing files, use git, install packages or publish anything. Write only research/behaviour_validation.py, research/behaviour_validation_findings.md and results/validation_*.csv. Scratch work goes in <scratch>/featC/. Seed everything; run from the project root with `uv run python`; keep each script under a minute with at most 3 processes.
>
> Final reply, concise: verdict on each of the five claims (stands / stands with changed wording / fails) with your own numbers; confirmed errors with file and line; the feasibility classifications with disagreements; your answers on i and j; whether any experiment is warranted and why; what you could not check.

**Output used:** `notebooks/market_c_ltv.ipynb`, `docs/SUMMARY.md`, `results/recommendation.csv`, and the agents' scripts and findings.

**Checks**
- Agent C rebuilt A's and B's main numbers with its own code. The lead recomputed B's correlations and variance ratios, and C's older-to-newer prediction, from the raw file.
- Overwriting every value after D30 changed no feature.
- The final notebook rebuilds the official counts and means separately from the recommendation code and compares them.

**Corrected**
- Scenario ranges had left out sampling error.
- Three claims about behaviour were too strong and were reworded.
- One miscount in Agent A's report (116 large gains, now 115).

## 6. Final decision review (2026-12-19)

**Prompt**

> I want you to conduct one more research and decision-review round
> before we consider this assignment finished.
>
> The previous round completed the behavioural investigation and the
> three deliverables. The current recommendation contains 37 observed
> values, 6 conditional planning estimates, 13 reported-only values,
> 34 scenario ranges and 46 unavailable values.
>
> I am satisfied that we have investigated a substantial number of
> candidate methods. I am not yet satisfied that the final decisions
> are as defensible, useful and reproducible as they could be.
>
> This round is about decision quality, statistical defensibility,
> practical usefulness and submission readiness.
>
> Do not assume the current recommendation is correct merely because
> it has passed the existing tests. Equally, do not assume that we
> need to change it.
>
> Start by reading:
>
> - docs/ASSIGNMENT_BRIEF.md
> - docs/DATA_DICTIONARY.md
> - AGENTS.md
> - OBJECTIVE.md
> - PROTOCOL.md, especially sections 10 and 11
> - experiments.md
> - note.md
> - docs/AI_PROMPTS.md, especially rounds 4 and 5
> - docs/SUMMARY.md
> - notebooks/market_c_ltv.ipynb
> - research/recommend.py
> - research/validation.py
> - results/recommendation.csv
> - results/recommendation_tolerance.csv
>
> Review the relevant earlier research and validation reports before
> proposing any additional analysis.
>
> The assignment rewards analytical judgement under limited data,
> appropriate use of mature-market evidence, clarity, reproducibility
> and practical usefulness.
>
> Treat those as the objective of this round.
>
> Do not optimise for the number of recommended values, the number
> of models tested or the sophistication of the analysis.
>
> I want you to delegate to three independent agents.
>
> Agent A and Agent B should work independently. Agent C should begin
> its independent review after A and B have completed their reports.
>
> You are responsible for synthesising their findings, challenging
> their conclusions and making the final decisions.
>
> ------------------------------------------------------------
> AGENT A — Statistical decision and extrapolation audit
> ------------------------------------------------------------
>
> Your role is to challenge the statistical justification of the
> current recommendations.
>
> The main unresolved issue is that the slowing-growth model did not
> pass the frozen adoption rules, but was subsequently selected for
> aurora and dune as a practical planning assumption.
>
> Investigate the following.
>
> 1. Decision consistency
>
> Reconcile OBJECTIVE.md acceptance criterion 6 with PROTOCOL.md
> section 11 and the actual recommendation code.
>
> Explain exactly which recommendations are permitted by the original
> validation rules, which depend on retrospective judgement, and
> which are supported only as scenarios.
>
> Do not change the frozen validation rules.
>
> Compare three possible recommendation policies:
>
> A. Observed recommendations only.
> B. The current observed plus conditional planning policy.
> C. Observed recommendations plus scenarios without a preferred
>    extrapolated point estimate.
>
> For each policy, explain:
>
> - What decision it enables.
> - What assumptions it requires.
> - What risks it creates.
> - What additional information would justify changing it.
> - Which policy you would recommend given the assignment.
>
> Do not invent a business loss function or an acceptable error.
>
> 2. Backtest coverage and transportability
>
> Reconstruct the existing retrospective tests by segment, forecast
> origin, target horizon and forecast lead.
>
> For every one of the six planning estimates, report:
>
> - Forecast origin and target.
> - Forecast lead.
> - Number of historical tests at the same lead.
> - Number of distinct origins and target horizons.
> - Whether the historical origins are comparable to the current
>   forecast origin.
> - The extent to which the tests share users or outcomes.
> - The errors of flat, log, production and supported Market A/B
>   alternatives where available.
>
> In particular, investigate the distinction between testing
> D90 to D210 and recommending D210 to D330.
>
> Both are 120-day leads, but their starting ages are different.
>
> Determine whether aggregate RMSE is concealing materially different
> performance at longer leads or later starting horizons.
>
> Do not treat overlapping backtests as independent observations.
> Do not interpret one successful historical case as evidence of
> reliable generalisation.
>
> 3. Decision sensitivity
>
> For each of the six planning estimates, quantify how much of the
> uncertainty comes from:
>
> - Uncertainty in the starting mean.
> - Choice of growth assumption.
> - Extreme users.
> - Cohort composition.
> - Extrapolation beyond previously observed ages.
> - Reference-market choice.
>
> Separate what can be measured from what cannot be identified.
>
> Avoid adding uncertainty components together unless the assumptions
> needed for doing so are justified.
>
> Identify whether any planning estimate should remain, be downgraded
> to a scenario, or be left unavailable.
>
> A decision to retain all six is acceptable if it is well defended.
>
> 4. Business tolerance
>
> Independently inspect research/recommend.py and the interpretation
> of recommendation_tolerance.csv.
>
> The current calculation uses half the interval width.
>
> Compare this with the maximum absolute distance between the
> recommended value and either endpoint.
>
> Compute both for tolerances 2, 5, 10, 15, 20 and 30 VTD.
>
> Explain the difference between:
>
> - Interval width.
> - Distance from the recommendation.
> - Sensitivity to assumptions.
> - Sampling uncertainty.
> - Predictive error.
>
> Check whether the summary and notebook currently imply more than
> these calculations can support.
>
> Observed bootstrap intervals and planning sensitivity ranges must
> not be interpreted as equivalent statistical objects.
>
> 5. Final output
>
> Produce a cell-level audit of the six planning estimates, a
> comparison of the three decision policies, the relevant historical
> evidence, any confirmed errors and your recommended action.
>
> Give the strongest argument against your own preferred policy.
>
> ------------------------------------------------------------
> AGENT B — Cohort, sparse evidence and market transfer
> ------------------------------------------------------------
>
> Your role is to investigate whether the existing data contain
> decision-relevant evidence that has not been fully used in the
> final recommendation.
>
> Do not undertake another unrestricted model search.
>
> 1. Cohort composition
>
> Distinguish mathematically and empirically between:
>
> A. The official cross-sectional mature-user mean.
> B. The chained paired-increment estimate in recommend.py.
> C. A genuinely fixed-cohort curve evaluated on the same users
>    throughout the chosen window.
>
> Explain whether the current description of same-user estimates
> is technically accurate.
>
> For aurora, borealis, cobalt and dune, compare the three curves at
> meaningful horizons.
>
> Use fixed cohorts defined only by maturity.
>
> Where possible, compare both the official maturity rule and the
> settled sensitivity rule.
>
> Quantify how much of the apparent curve movement is attributable
> to changes in the eligible population and how much is attributable
> to within-user value changes.
>
> Pay particular attention to aurora D120 and D180.
>
> Do not claim that these data identify age effects separately from
> all calendar or cohort effects.
>
> Explain the implications for:
>
> - Describing historical mature users.
> - Estimating the average Market C FTD user.
> - Applying a curve to future acquisitions.
>
> Preserve the assignment's official observed values.
>
> 2. Evidence below the production threshold
>
> The production threshold is 500 FTDs.
>
> Do not lower or redefine it.
>
> However, investigate whether observations below 500 provide useful
> diagnostic evidence about the assumptions behind the planning
> estimates.
>
> In particular, dune has:
>
> - 477 mature users at D240.
> - 183 mature users at D330.
> - 116 mature users at D360.
>
> For unsupported horizons with available users, calculate:
>
> - Official observed mean.
> - Mean at the last supported horizon for those same users.
> - Paired increment to the target horizon.
> - The increment implied by the current planning assumption.
> - The influence of the largest positive and negative contributors.
> - Appropriate uncertainty diagnostics.
> - The difference between official and settled results.
>
> Explain whether these observations are consistent with, challenge,
> or are too imprecise to distinguish the planning assumptions.
>
> Do not call them independent validation.
> Do not promote them to supported observations.
> Do not use future information to construct earlier predictions.
>
> 3. Market A and Market B
>
> Reassess the role of mature-market evidence in the final decision.
>
> The existing anchored comparison for aurora reports very similar
> retrospective errors for Market A growth and Market C log growth.
>
> Investigate:
>
> - Whether the difference is meaningful.
> - Whether the apparent similarity survives changes in origin,
>   lead, cohort and influential users.
> - Whether A/B smoothing affects the interpretation.
> - Whether the references contain incremental information beyond
>   Market C's own curve.
> - Whether a supported Market A cell is a defensible eligibility
>   condition for planning estimates.
> - What recommendations would change if Market A were unavailable.
> - What risks would arise if Market C behaved more like Market B.
>
> Only use reference cells which are observed, have at least 500
> FTDs and have available VTD values at all required endpoints.
>
> Never use extrapolated reference values as evidence or truth.
>
> 4. Scenario construction
>
> Audit whether the published planning and scenario ranges include
> the assumptions they claim to include.
>
> For example, aurora D210 has a planning estimate near 32, a
> sensitivity range near 17 to 50 and a Market B scenario near 57.
>
> Explain whether excluding that scenario from the main range is
> justified and how it should be communicated.
>
> Distinguish a central planning range from an adverse or alternative
> stress scenario.
>
> Do not assign probabilities that cannot be estimated.
>
> 5. Final output
>
> Provide an evidence table by segment, the most important numerical
> comparisons, the implications for the six planning estimates and
> the limitations of your conclusions.
>
> Recommend only analyses or visualisations that materially improve
> the final business decision.
>
> ------------------------------------------------------------
> AGENT C — Independent reviewer, hiring manager and reproducibility
> ------------------------------------------------------------
>
> You are the independent reviewer.
>
> First read the original assignment without relying on the previous
> agents' conclusions.
>
> Evaluate the submitted work as if you were the hiring manager
> reviewing a take-home assignment.
>
> Then read Agent A and Agent B's findings and independently verify
> their most important numerical claims.
>
> 1. Assignment compliance
>
> Create a requirement-by-requirement audit covering all six analysis
> requirements and all three deliverables.
>
> For each requirement, identify:
>
> - Where it is addressed.
> - The evidence supporting it.
> - What remains unclear or unsupported.
> - Whether it passes, needs clarification or needs correction.
>
> Check all 136 cells.
>
> 2. Independent numerical checks
>
> Recompute the most consequential results from the supplied raw
> data without calling the recommendation functions being checked.
>
> Verify at least:
>
> - Mature-user counts and observed means.
> - The six sign-fragile observations.
> - The six planning estimates.
> - The longest-lead backtest coverage.
> - The tolerance calculations.
> - Aurora's cohort comparisons.
> - Dune's unsupported paired increments.
> - The Market A/B eligibility conditions.
> - The construction of planning and scenario ranges.
>
> Check for leakage, incorrect denominators, accidental selection of
> favourable evidence, inappropriate claims of independence and
> inconsistent definitions across files.
>
> 3. Business interpretation
>
> Assume you are a business stakeholder receiving this analysis.
>
> Can you determine:
>
> - Which numbers can be used directly?
> - Which numbers depend on explicit assumptions?
> - Which numbers are historical observations only?
> - Which numbers should not be used?
> - What could materially change each decision?
> - When the analysis should be refreshed?
>
> Identify misleading wording, false precision and conclusions that
> are stronger than the evidence.
>
> Challenge the usefulness of extremely wide ranges.
>
> Explain whether a range adds information or merely creates the
> appearance of completeness.
>
> 4. Reproducibility and submission audit
>
> Inspect the actual dependencies of notebooks/market_c_ltv.ipynb.
>
> Determine whether the notebook can be executed from the three
> deliverables alone.
>
> Identify all required scripts, data files, precomputed CSVs,
> environment files and commands.
>
> Distinguish:
>
> - Re-executing the final notebook using saved results.
> - Rebuilding the recommendation table.
> - Reproducing the underlying research results from raw inputs.
>
> Test the intended submission from a clean temporary directory.
>
> Separately test what happens when precomputed results are absent.
>
> Check that the final summary renders to no more than two readable
> pages, including tables.
>
> Review whether the repository contains obsolete notebooks or
> intermediate results that could confuse an evaluator.
>
> Do not delete historical research.
>
> 5. Adversarial interview
>
> Write the ten strongest technical and business questions that a
> skeptical interviewer could ask about this work.
>
> For each question, provide:
>
> - Why the concern is legitimate.
> - The strongest evidence-based answer.
> - What remains unknown.
> - Whether the submission should be changed before the interview.
>
> 6. Final output
>
> Rank confirmed issues by severity:
>
> - Submission blocker.
> - Material analytical weakness.
> - Communication issue.
> - Optional improvement.
>
> Give file names and line numbers wherever possible.
>
> Do not simply endorse the earlier agents' conclusions.
>
> ------------------------------------------------------------
> RULES FOR ALL AGENTS
> ------------------------------------------------------------
>
> Use only the supplied data.
>
> Follow AGENTS.md, OBJECTIVE.md and PROTOCOL.md.
>
> The official maturity rule is days_observed >= n.
>
> Keep the 13-day settled definition as the established sensitivity
> and backtest convention.
>
> Do not silently remove, cap or alter extreme users.
>
> Do not interpret VTD changes as betting volume, deposits,
> withdrawals, engagement or cash-outs.
>
> Do not change the frozen validation rules.
>
> Do not select thresholds by looking for more attractive results.
>
> Distinguish established observations, hypotheses, assumptions and
> business judgements.
>
> Distinguish a retrospective diagnostic from a genuinely new
> predictive experiment.
>
> Use existing experiments wherever possible.
>
> If a genuinely new candidate is proposed, explain:
>
> - What existing recommendation it could change.
> - Why previous experiments do not answer the question.
> - The exact estimator and assumptions.
> - The baseline.
> - The failure criterion.
> - Whether sufficient information exists to evaluate it.
>
> Register any new candidate in experiments.md before running it,
> and follow the existing amendment procedure.
>
> No unrestricted model competition.
>
> All agents should write separate scripts, findings and results.
> Avoid concurrent edits to shared deliverables.
>
> Use uv, fixed random seeds and reproducible commands.
>
> Do not publish anything or modify the supplied data.
>
> ------------------------------------------------------------
> LEAD AGENT — SYNTHESIS AND IMPLEMENTATION
> ------------------------------------------------------------
>
> After receiving the three reports, independently verify the most
> important findings.
>
> Do not decide by majority vote.
>
> Resolve disagreements using the assignment, the estimand,
> the quality of evidence and the consequences of the decision.
>
> For each substantive finding, state:
>
> - What was discovered.
> - Whether it changes a number, a status, an assumption or wording.
> - What action you took.
> - Why that action is justified.
>
> Then implement the necessary improvements.
>
> 1. Recommendation
>
> Reconsider all six planning estimates individually.
>
> Retain, downgrade or remove them according to the evidence.
>
> Do not force a change.
>
> Keep the distinction between observed evidence, conditional
> planning estimates, historical reports, scenarios and unavailable
> values explicit.
>
> Ensure every cell has a defensible reason.
>
> Reconcile the objective, protocol, recommendation code and
> documentation without rewriting historical validation outcomes.
>
> 2. Final notebook
>
> Make notebooks/market_c_ltv.ipynb a coherent, self-contained
> analytical narrative for an evaluator.
>
> Prioritise the assignment's six questions.
>
> Include only visualisations that improve understanding or affect
> a decision.
>
> Consider:
>
> - A segment-by-horizon support and recommendation map.
> - Observed curves with uncertainty and conditional extensions.
> - A cohort-composition comparison.
> - A forecast-lead and backtest-coverage diagnostic.
> - A comparison of Market C growth and supported reference growth.
> - An extreme-user sensitivity comparison.
>
> Do not include every research experiment in the final notebook.
>
> Keep the main recommendation visible before the technical details.
>
> 3. Written summary
>
> Revise docs/SUMMARY.md for a business reader.
>
> Use at most two rendered pages.
>
> Include:
>
> - The recommendation by segment.
> - Which horizons can be used and for what purpose.
> - The assumptions behind conditional estimates.
> - The most consequential risks.
> - Why Market A/B were or were not used.
> - What would cause the recommendation to change.
> - Practical refresh and monitoring guidance.
>
> Avoid technical detail that does not affect a decision.
>
> Do not present sensitivity ranges as forecast probabilities.
>
> Generate and inspect a readable PDF version.
>
> 4. Submission package
>
> Prepare a concise README with:
>
> - What the assignment asks.
> - Which files to read first.
> - Environment setup.
> - Expected data locations.
> - Exact reproduction commands.
> - Dependencies on precomputed results.
> - Where to find the final recommendation table.
> - Which files belong to historical research.
>
> Provide a minimal submission manifest or submission directory
> containing everything needed for the evaluator to reproduce the
> final work, without including the supplied data.
>
> Preserve the original research repository.
>
> 5. Verification
>
> Run the existing acceptance suite and add regression tests for
> confirmed issues.
>
> Verify the final notebook from a clean kernel.
>
> Verify the intended submission in a clean temporary directory.
>
> Where possible, rebuild the necessary research outputs from raw
> inputs and compare them with the submitted outputs.
>
> Verify that the summary and notebook agree with recommendation.csv.
>
> Render the summary and verify the actual page count.
>
> Update docs/AI_PROMPTS.md with this round's prompts, delegated
> prompts, checks, corrections and rejected suggestions.
>
> Do not commit until all required tests pass.
> Do not push or publish anything.
>
> ------------------------------------------------------------
> FINAL RESPONSE
> ------------------------------------------------------------
>
> Answer the following clearly and concisely.
>
> 1. What were the strongest weaknesses in the previous submission?
>
> 2. Which of the six planning estimates survived the review, and
>    what specific evidence supports each one?
>
> 3. Did the cohort and below-threshold observations materially
>    change our conclusions?
>
> 4. Is the role of Market A and Market B now defensible?
>
> 5. Were any uncertainty or tolerance calculations misleading?
>
> 6. What has changed in the recommendation table, notebook and
>    summary?
>
> 7. Can an evaluator reproduce the submitted analysis from a clean
>    environment? What still depends on saved results?
>
> 8. What are the five hardest interview questions I should prepare
>    for?
>
> 9. What remains fundamentally unknowable with the supplied data?
>
> 10. Is there any further analysis that would materially improve
>     this assignment? If not, say so and stop.
>
> Give the final submission file list, verification results and any
> remaining limitations.
>
> The goal is a submission that a skeptical senior data scientist
> can inspect, reproduce and defend, while a business stakeholder
> can understand and use.

**Delegation:** three agents. Each received its own section of the prompt above, word for word, plus the instructions below. C started after A and B reported.

### Final review A: decisions and extrapolation

> You are Agent A in the final review of a take-home assignment at <project>. Work directly; do not delegate.
>
> Your full brief, in the user's own words, is <scratch>/round6/brief_A.md. Read it first and answer every numbered item in it, including the rules at the end. Another agent covers cohorts, sparse evidence and market transfer; do not coordinate with it.
>
> Read before analysing: docs/ASSIGNMENT_BRIEF.md, docs/DATA_DICTIONARY.md, AGENTS.md, OBJECTIVE.md, PROTOCOL.md (sections 10 and 11), experiments.md, note.md, docs/SUMMARY.md, notebooks/market_c_ltv.ipynb (text cells), research/recommend.py, validation.py, models.py, backtest.py, agent_b.py (experiment X1), and results/recommendation.csv, recommendation_tolerance.csv, e1_cells.csv, x1_anchored.csv.
>
> Facts to save you time (verify what you rely on):
> - The 37 backtest tests are in results/e1_cells.csv with segment, days_back, base, horizon and lead. They use settled users (days_observed >= n + 13); recommendations use official users (days_observed >= n).
> - The six planning estimates are aurora D210 and D240 (from D180) and dune D240, D270, D300, D330 (from D210). Their value is the official last mean plus k*ln(h/last), with k fitted from D7 to the last horizon on the same users.
> - The longest tested leads, 100 and 120 days, are in LEAD in recommend.py. Check whether lead there is measured the same way as for the six estimates, and whether "100 days" for aurora matches the actual horizon gaps.
>
> Report for each estimate the tests at the same lead, and separately those at the same or later starting age. Where nothing comparable exists, say so plainly. Show errors cell by cell for the long leads, not only as an RMSE.
>
> Constraints: no new forecasting candidate and no change to the frozen rules. Do not edit existing files, use git, install packages or publish anything. Write only research/final_review_a.py, research/final_review_a_findings.md and results/review_a_*.csv. Scratch work goes in <scratch>/round6/A/. Seed everything, run from the project root with `uv run python`, keep each script under a minute and use at most 3 processes.
>
> Final reply, concise but complete: the table for the six estimates with a verdict on each; the three policies compared and your choice; the tolerance table computed both ways; confirmed errors with file and line; the strongest argument against your own choice; what can't be determined.

### Final review B: cohorts, sparse data, transfer

> You are Agent B in the final review of a take-home assignment at <project>. Work directly; do not delegate.
>
> Your full brief, in the user's own words, is <scratch>/round6/brief_B.md. Read it first and answer every numbered item in it, including the rules at the end. Another agent covers decision policy, backtest coverage and tolerance; do not coordinate with it.
>
> Read before analysing: docs/ASSIGNMENT_BRIEF.md, docs/DATA_DICTIONARY.md, AGENTS.md, PROTOCOL.md (sections 10 and 11), experiments.md (E4, E6, X1-X3 and the behavioural section), note.md, docs/SUMMARY.md, notebooks/market_c_ltv.ipynb (text cells), research/recommend.py, validation.py, agent_b.py, agent_b_findings.md, behaviour_estimators_findings.md, and results/recommendation.csv, x1_anchored.csv, e4_cohort.csv.
>
> Points to settle precisely:
> - recommend.py's `same_user_steps` adds, for each interval, the mean change among users mature at that interval's end. The users therefore differ between steps. The summary and notebook call this "following the same users". Say whether that is accurate and give exact replacement wording.
> - For a fixed cohort, use users mature at the window's end and compute their mean at every earlier horizon. Decompose the movement of the official curve between two horizons into change within the same users and change in who is eligible, with an identity that sums exactly, and check it numerically.
> - Dune below 500 users: report the paired change since D210 at D240, D270, D300, D330 and D360 under both maturity rules, with intervals, the largest positive and negative contributors, and the result without each. State what the planning assumption implies for the same interval and whether the data can tell it apart from no growth, Market A's growth, Market B's growth and a straight line.
> - Aurora: no users reach D210, so say what, if anything, below-threshold data can tell us there.
> - Market A versus log growth: compare errors by origin and lead, then without the most influential users. Judge whether needing a supported Market A cell does any real work as an eligibility rule.
>
> Constraints: no new forecasting candidate, no change to the 500 threshold or the frozen rules, and no A/B cell that is extrapolated, has fewer than 500 FTDs or lacks a value. Do not edit existing files, use git, install packages or publish anything. Write only research/final_review_b.py, research/final_review_b_findings.md and results/review_b_*.csv. Scratch work goes in <scratch>/round6/B/. Seed everything, run from the project root with `uv run python`, keep each script under a minute and use at most 3 processes.
>
> Final reply, concise but complete: the evidence table by segment; the cohort decomposition for aurora D120 and D180; the dune table; the verdict on Market A's and B's role; whether the ranges include what they claim, with a recommended way to show Market B for aurora; what this means for each planning estimate; which charts are worth adding; and the limits of your conclusions.

### Final review C: hiring manager and reproducibility

> You are Agent C, the independent reviewer of a take-home assignment at <project>. Work directly; do not delegate.
>
> Your full brief, in the user's own words, is <scratch>/round6/brief_C.md. Read it first and answer every numbered item in it, including the rules at the end.
>
> Order matters. First read docs/ASSIGNMENT_BRIEF.md and docs/DATA_DICTIONARY.md, then the three deliverables (notebooks/market_c_ltv.ipynb, docs/SUMMARY.md, docs/AI_PROMPTS.md) and results/recommendation.csv, and write down your own judgement as a hiring manager. Only then read AGENTS.md, OBJECTIVE.md, PROTOCOL.md, experiments.md, research/recommend.py, and the two reports to challenge: research/final_review_a_findings.md and research/final_review_b_findings.md (tables in results/review_a_*.csv and results/review_b_*.csv).
>
> The two agents disagree. A would turn all six planning estimates (aurora D210, D240; dune D240, D270, D300, D330) into scenarios. B would keep all six with warnings. Give your own verdict on each of the six with its strongest reason, and say whether the evidence separates them from one another. Don't split the difference for its own sake.
>
> Numerical checks: write your own code from the raw parquet files and don't call functions in research/. Include the checks in your brief, plus these from A and B:
> - aurora's past error is 3.8 for growth but about 11.0 for the full value;
> - the recommended growth rate (one fixed group) differs from the backtested one (chained steps);
> - the settled backtest starting aurora at D150 would give a lower value than the official start at D180;
> - dune's result depends on user_07420;
> - "following the same users" is not what the 25.1 for aurora measures;
> - planning ranges and scenario ranges use different rules.
>
> Reproducibility: copy with `git clone` or cp into <scratch>/round6/C/ and test there. Never modify or run the notebook in place in the project. Test at least: (1) the three deliverables alone; (2) the notebook with its real dependencies and saved results; (3) the same without results/*.csv, then the shortest command sequence that rebuilds what it needs from raw data; (4) which files that minimal package needs. The data folder is ignored by git, so copy data/ separately. List exact commands and errors. Run independent checks in parallel (at most 3 processes) and keep each script under about a minute.
>
> Summary length: render with `uv run --with pymupdf python <scratch>/pdf.py docs/SUMMARY.md <your scratch folder>/summary.pdf`. It prints the page count and saves page images beside the PDF. Look at the pages and judge readability.
>
> For the ten interview questions, aim for what a sceptical senior data scientist would really ask, with numbers in the answers.
>
> Constraints: no new forecasting candidate and no change to the frozen rules. Do not edit existing files, commit, install packages into the project or publish anything. Write only research/final_review_c.py, research/final_review_c_findings.md and results/review_c_*.csv in the project.
>
> Final reply, concise but complete: issues ranked as submission blocker, material analytical weakness, communication issue or optional improvement, with file and line; your verdict on each of the six estimates; the compliance table; which of A's and B's claims you confirmed or rejected; the minimal file list and commands for reproduction; the ten questions in one line each (full answers in the findings file); and what you could not check.

**Output used:** `research/recommend.py`, `results/recommendation.csv`, the final notebook and summary, `README.md`, and the agents' findings in `research/final_review_*_findings.md`.

**Checks**
- The lead recomputed from the raw file: A's error figures, B's dune and aurora groups, and C's D240 argument and refresh dates.
- C rebuilt all 136 counts, means and statuses with its own code.
- The submission folder was run from a clean directory, with and without saved results.

**Corrected**
- Six planning estimates withdrawn; the reasons are in `note.md`.
- The growth rate, tolerance measure and range rule.
- Four misleading statements in the summary and notebook.

**Suggestions not followed**
- B: keep all six estimates with warnings.
- C: add a `just` recipe as the evaluator's main route. The README uses plain `uv` commands, so `just` isn't needed.

## 7. Editorial and submission review (2026-12-19)

**Prompt**

> I consider the research phase of this assignment complete.
>
> The latest decision review withdrew all six planning estimates.
> I agree with the direction of that decision.
>
> The current recommendation is:
>
> - 37 observed recommendations.
> - 6 observations reported only because one user sets the sign.
> - 7 observations reported only because of low support.
> - 40 scenario ranges.
> - 46 unavailable cells.
>
> I want one final editorial, consistency and submission review.
>
> Work directly. Do not delegate.
>
> Do not start another research round, introduce new models, run
> new candidate experiments or search for ways to increase coverage.
>
> Read:
>
> - docs/ASSIGNMENT_BRIEF.md
> - docs/DATA_DICTIONARY.md
> - AGENTS.md
> - OBJECTIVE.md
> - PROTOCOL.md section 11
> - README.md
> - docs/SUMMARY.md
> - notebooks/market_c_ltv.ipynb
> - results/recommendation.csv
> - SUBMISSION_FILES.txt
>
> Review the following specific concerns independently.
>
> 1. Dune D240 refresh expectation
>
> The summary currently says that D240 will likely be near 36.
>
> The users expected to reach D240 in approximately five days
> currently average about 36.5 using their latest eligible D210
> or D240 observations.
>
> Verify this calculation directly from the supplied data.
>
> Distinguish the currently recorded values from the future
> observed D240 mean.
>
> Avoid presenting this calculation as a forecast or implying
> that additional value changes are negligible.
>
> 2. Aurora cohort interpretation
>
> The summary associates the difference between 25.1 and 30.7
> with newer users potentially being worth less.
>
> Verify the exact estimand of the chained paired-increment
> calculation.
>
> Explain the result as sensitivity to cohort composition.
>
> Do not imply that 25.1 is an observed D180 value for newer
> users or a prediction of their eventual value.
>
> 3. Behavioural claims
>
> Review statements such as:
>
> "It explains the uncertainty but can't reduce it."
>
> The existing research shows that the tested features did not
> reliably improve estimates of average net growth.
>
> Avoid claiming that behavioural information could never improve
> an estimate.
>
> Respect the limitations of statistical power.
>
> 4. Meaning of a recommendation
>
> Make sure a business reader understands exactly what
> "recommended" means.
>
> For example, dune D210 passes the sample size and sign-stability
> rules, but has a wide interval and substantial sensitivity to
> one user.
>
> Describe recommended values as historical reference values
> under the stated operational rules.
>
> Explain that using them for acquisition spending or future
> cohorts requires additional business assumptions and an
> acceptable level of risk.
>
> Do not invent a new threshold or change the current
> recommendation policy.
>
> 5. Reasons for withdrawing the planning estimates
>
> Ensure the explanation does not suggest that the sparse dune
> observations alone statistically disprove the previous growth
> assumption.
>
> Explain the combined evidence:
>
> - Limited backtest coverage.
> - Later forecast origins than those previously tested.
> - Uncertainty in the starting level.
> - Sensitivity to cohort composition.
> - Sparse observations that challenge the assumptions.
> - Failure to pass the frozen validation criteria.
>
> Distinguish disagreement in point estimates from statistically
> established evidence against a method.
>
> 6. Final consistency review
>
> Check the README, notebook, summary, recommendation table and
> AI prompt record for:
>
> - Superseded claims presented as current conclusions.
> - Incorrect counts or numerical descriptions.
> - Confusion between scenarios and forecasts.
> - Confusion between bootstrap intervals and scenario ranges.
> - Claims stronger than the available evidence.
> - Unnecessary technical detail.
> - Missing or incorrect reproduction instructions.
>
> Preserve historical prompts and research records.
>
> Do not rewrite earlier results to make the final decision
> appear predetermined.
>
> 7. Submission verification
>
> After any necessary corrections:
>
> - Run just test.
> - Run just run.
> - Run just package.
> - Verify the rendered PDF is readable and no more than two pages.
> - Verify the submission package contains all required files.
> - Verify the supplied raw data is excluded.
> - Verify the final recommendation CSV is unchanged unless a
>   genuine computational error has been independently confirmed.
> - Verify the notebook contains no execution errors.
> - Update docs/AI_PROMPTS.md with this final review and how the
>   suggestions were checked.
>
> Preserve the current five statuses, frozen validation rules
> and historical research.
>
> Do not publish or push anything.
>
> Final response:
>
> 1. Which concerns were confirmed?
> 2. What wording or documentation changed?
> 3. Did any recommendation or numerical result change?
> 4. Which verification checks passed?
> 5. Is the submission ready?
> 6. Are there any actual submission blockers remaining?
>
> If there are no blockers, stop.
>
> Do not propose another modelling or research round simply
> because further analysis is possible.

**Delegation:** none.

**How each concern was checked**

| Concern | Check | Outcome |
|---|---|---|
| Dune D240 | Recomputed from the raw file: 477 users at D240 average 36.2, 25 pending users average 42.2 at D210, together 36.5, or 22.6 without one user | Confirmed. "Likely near 36" replaced by today's status |
| Aurora 25.1 | Recomputed as a sum of step averages over changing users: 25.07 | Confirmed. Described as sensitivity to who is counted |
| Behaviour | Compared with the older-to-newer test and the 126 VTD detection limit | Confirmed. "Can't reduce it" replaced |
| Meaning of "recommended" | Read as a business reader, using dune D210 | Confirmed. Defined in the summary, notebook, README and protocol |
| Reasons for withdrawal | Compared with the test coverage and dune's intervals | Confirmed. Now presented as combined evidence |
| Consistency | Read every current document against the table | Two errors fixed in the notebook: it reads four saved tables, not three, and slowing growth did not have the lowest past error in aurora or dune, only lower error than no growth. Market B's growth "fitted past data poorly" replaces "contradicted" |

**Not changed:** the recommendation table, statuses, validation rules and earlier prompts and records.

## 8. Data-generating process review (2026-12-19)

**Prompt**

> I want to reopen one specific aspect of this assignment before
> we consider the analytical work complete.
>
> The current submission has already completed model comparison,
> retrospective validation, behavioural feature investigation,
> decision review and reproducibility checks.
>
> The current recommendation contains 37 observed recommendations,
> 13 historical-only observations, 40 scenario ranges and 46
> unavailable values.
>
> I do not want another unrestricted modelling competition.
>
> My concern is more fundamental.
>
> I want to understand whether we have sufficiently investigated
> the data generating process behind the observed user trajectories,
> segment differences, extreme values and apparent LTV growth.
>
> I need to be able to explain why the statistical methods,
> preprocessing decisions and extrapolation assumptions are
> appropriate for the business problem.
>
> At present, I can explain many of the calculations, but I cannot
> always explain what underlying mechanism makes them reasonable.
>
> This round should improve the actual assignment and its analytical
> narrative.
>
> It is not a teaching exercise or a request for an interview guide.
>
> You may challenge the current recommendation if the evidence
> justifies doing so. Do not assume it needs to change.
>
> ------------------------------------------------------------
> 1. READ THE EXISTING PROJECT
> ------------------------------------------------------------
>
> Read:
>
> - docs/ASSIGNMENT_BRIEF.md
> - docs/DATA_DICTIONARY.md
> - AGENTS.md
> - OBJECTIVE.md
> - PROTOCOL.md
> - experiments.md
> - note.md
> - docs/AI_PROMPTS.md
> - docs/SUMMARY.md
> - notebooks/market_c_ltv.ipynb
>
> Review the relevant existing research, particularly:
>
> - research/ws1_findings.md
> - research/ws2_findings.md
> - research/ws3_findings.md
> - research/behaviour_findings.md
> - research/behaviour_estimators_findings.md
> - research/behaviour_validation_findings.md
> - research/final_review_a_findings.md
> - research/final_review_b_findings.md
> - research/final_review_c_findings.md
>
> Also inspect the current recommendation code, validation code
> and relevant results tables.
>
> Before conducting new analyses, identify:
>
> - What has already been established.
> - What has already been tested and not adopted.
> - What has only been hypothesised.
> - What remains genuinely unresolved.
> - What existing evidence can be reorganised to answer the
>   questions below.
>
> Avoid repeating previous experiments unnecessarily.
>
> ------------------------------------------------------------
> 2. RESEARCH OBJECTIVE
> ------------------------------------------------------------
>
> The central research question is:
>
> How do user-level value-generating processes, population
> composition and observation mechanisms combine to produce
> the segment-level VTD curves observed in Market C?
>
> Which components are sufficiently stable and identifiable
> to support extrapolation, and which are not?
>
> For every major finding, follow this reasoning structure:
>
> 1. Observation.
> 2. Possible data generating mechanisms.
> 3. Competing hypotheses.
> 4. Observable implications.
> 5. Evidence supporting or challenging each explanation.
> 6. What remains unidentified.
> 7. Consequences for preprocessing.
> 8. Consequences for modelling and extrapolation.
> 9. Consequences for the business recommendation.
>
> Do not infer a mechanism simply because it provides a
> plausible explanation for the data.
>
> Distinguish descriptive identities, statistical associations,
> predictive evidence and causal interpretations.
>
> Use only the supplied data.
>
> ------------------------------------------------------------
> 3. RESEARCH ORGANISATION
> ------------------------------------------------------------
>
> Delegate to three independent research agents.
>
> Agent A: business semantics, population structure and segment
> composition.
>
> Agent B: user-level value generation, extreme observations
> and behavioural trajectories.
>
> Agent C: mathematical modelling, identifiability and
> extrapolation assumptions.
>
> Agents A and B may work independently.
>
> Agent C should first review the existing mathematical research,
> then incorporate and challenge A and B's findings.
>
> You are the lead researcher.
>
> You are responsible for independently verifying important
> findings, resolving disagreements and integrating the work
> into the actual assignment.
>
> ------------------------------------------------------------
> AGENT A — BUSINESS SEMANTICS AND POPULATION STRUCTURE
> ------------------------------------------------------------
>
> Start from the assignment definition.
>
> The supplied entities are anonymised acquisition segments.
> Their real-world identities are unknown.
>
> Do not assume that aurora, dune or any other alias represents
> a particular game, marketing channel, campaign or product.
>
> Investigate what can and cannot be inferred from the data
> about their role in the value-generating process.
>
> 1. Define the statistical and business hierarchy.
>
> Distinguish:
>
> - Market-level LTV.
> - Acquisition-segment-level LTV.
> - Individual conditional LTV.
> - Historical mature-user averages.
> - Expected value for future acquisitions.
>
> Explain exactly which of these the assignment requires.
>
> Explain what additional assumptions and population weights
> would be needed to aggregate segment-level estimates into
> a market-level LTV.
>
> Distinguish an acquisition-time prediction from a prediction
> updated after observing D7, D30 or D90 behaviour.
>
> 2. Develop competing explanations for segment differences.
>
> Consider at least:
>
> H1. Segments acquire different mixtures of user types.
>
> H2. Users with comparable early characteristics follow
> different subsequent value trajectories across segments.
>
> H3. Apparent segment differences are largely caused by
> sampling variability and extreme observations.
>
> H4. Differences arise partly from acquisition timing,
> cohort composition or unequal maturity.
>
> H5. Different underlying product, campaign or acquisition
> mechanisms could produce different value processes, but
> their identities cannot be established.
>
> For each hypothesis, state its observable implications
> and what evidence could distinguish it from alternatives.
>
> 3. Construct a population profile for each segment.
>
> Using comparable maturity windows, report where available:
>
> - Number of users.
> - Acquisition-age distribution.
> - Early VTD distributions.
> - Proportion with zero observed VTD.
> - Proportion with no subsequent observed changes.
> - Distribution of change counts.
> - Recency of observed changes.
> - Absolute movement.
> - Signed net movement.
> - Positive and negative tail contributions.
> - Concentration of total movement.
> - Influence of individual users.
> - Differences between older and newer acquisition cohorts.
>
> Use appropriate uncertainty diagnostics.
>
> Do not compare populations with materially different
> observation windows without showing the consequences.
>
> 4. Separate population composition from conditional value.
>
> Investigate the decomposition:
>
> E[V(t) | segment]
> =
> sum over groups of
> P(group | segment) × E[V(t) | group, segment].
>
> Use existing early-observable behavioural group definitions
> where appropriate.
>
> Distinguish:
>
> - Differences in the proportions of behavioural groups.
> - Differences in value within comparable groups.
> - Differences driven by extreme users.
> - Differences caused by maturity and cohort composition.
>
> Where useful, perform descriptive standardisation using a
> common group composition.
>
> State the reference population, overlap requirements,
> uncertainty, sensitivity to group definitions and the effect
> of sparse groups.
>
> Do not interpret this as a causal decomposition.
>
> Do not classify users using the future outcomes being explained.
>
> Determine whether segment differences appear to arise
> primarily from population mix, conditional value differences,
> or insufficient information to distinguish them.
>
> 5. Implications for mature-market transfer.
>
> If segments represent acquisition populations, explain
> what would need to be similar across markets before an
> A/B curve could inform Market C.
>
> Consider:
>
> - User composition.
> - Initial value.
> - Frequency of value changes.
> - Conditional magnitude.
> - Tail behaviour.
> - Cohort stability.
> - Observation and smoothing differences.
>
> Identify which of these can actually be examined with
> the supplied aggregate A/B curves.
>
> Do not infer user-level similarity from aggregate curve
> similarity.
>
> Final output:
>
> A population and segment-mechanism report, with numerical
> evidence, competing explanations and explicit implications
> for model choice and cross-market borrowing.
>
> ------------------------------------------------------------
> AGENT B — USER TRAJECTORIES AND EXTREME VALUE GENERATION
> ------------------------------------------------------------
>
> Your role is to investigate how user-level trajectories
> generate the observed averages and their uncertainty.
>
> The existing behavioural work found that early movement
> predicts aspects of later movement, but has not reliably
> improved estimates of net value.
>
> Build on those findings.
>
> 1. Define the observable process.
>
> For each pair of successive horizons, define:
>
> Delta V = V(t2) - V(t1).
>
> Distinguish:
>
> - Zero recorded net change.
> - Positive net change.
> - Negative net change.
> - Absolute movement.
> - Cumulative value.
> - Sign reversal.
> - Concentrated jumps.
> - Persistent high or low value.
>
> Explain exactly what these variables reveal and what they
> cannot reveal about user behaviour.
>
> The data contain no direct observations of login frequency,
> betting volume, transaction count, deposits, withdrawals,
> settlement events or true churn.
>
> Treat these as possible latent mechanisms only.
>
> Explain how multiple distinct underlying event histories
> could produce the same observed VTD trajectory.
>
> 2. Investigate competing mechanisms for extreme observations.
>
> Consider:
>
> H1. Persistent high-value users.
>
> H2. Users experiencing rare large positive or negative jumps.
>
> H3. Users with frequent, high-magnitude changes in both
> directions.
>
> H4. Users with high initial value followed by little recorded
> movement.
>
> H5. Delayed recording, concentrated settlement or another
> observation-process effect.
>
> H6. Data-quality problems.
>
> H7. Apparent behavioural types arising from random variation
> within a heterogeneous stochastic process.
>
> For each, derive observable implications.
>
> Do not claim to identify real-world causes that cannot be
> verified from the supplied files.
>
> 3. Audit extreme-user trajectories.
>
> Inspect every user who ever exceeds the previously established
> absolute VTD threshold of 5,000 at an eligible horizon.
>
> Also inspect the most influential users in the supported
> segment-horizon cells.
>
> For each relevant user, report:
>
> - Segment.
> - Available observation age.
> - First observed value.
> - Early value and movement.
> - First horizon at which the observation becomes extreme.
> - Largest positive and negative interval changes.
> - Whether the trajectory is dominated by one interval.
> - Persistence or reversal of the extreme value.
> - Effect on segment means across horizons.
> - Effect on growth estimates and apparent curve shape.
> - Whether the user could have been distinguished using
>   information available at earlier cutoffs.
>
> Use anonymised case labels in presentation materials.
>
> Plot the actual trajectories with eligible observations only.
>
> Separate retrospective identification of an extreme user
> from genuinely prospective detection.
>
> 4. Determine whether the illustrative cases represent
> broader population structure.
>
> Investigate whether these trajectories are isolated examples
> or part of recurring patterns.
>
> For example:
>
> - Early ordinary users who later become extreme.
> - Early high-value users who remain high.
> - Early high-value users who subsequently reverse sign.
> - Users with no early observed change but high initial value.
> - Users whose later movement is concentrated in one interval.
>
> Use the earlier research definitions where possible.
>
> Report denominators, sample sizes, uncertainty and sensitivity
> to the definitions.
>
> Do not create behavioural categories simply because the
> resulting charts look convincing.
>
> Do not treat descriptive groups as established latent user types.
>
> 5. Decompose the observed value growth.
>
> At segment and interval level, calculate the exact identity:
>
> E[Delta V]
> =
> P(Delta V > 0) × E[Delta V | Delta V > 0]
> -
> P(Delta V < 0) × E[abs(Delta V) | Delta V < 0].
>
> Also show the zero-change probability.
>
> Report:
>
> - Positive change frequency.
> - Negative change frequency.
> - Conditional positive magnitude.
> - Conditional negative magnitude.
> - Contribution of extreme changes.
> - Contribution of ordinary changes.
> - Resulting net change.
>
> Use the same eligible users at both endpoints for each
> paired increment.
>
> Account for unequal time intervals.
>
> Distinguish endpoint net changes from underlying transaction
> frequency and event severity.
>
> Explain whether apparent slowing growth is associated with:
>
> - Fewer users changing.
> - Smaller conditional changes.
> - Greater cancellation of positive and negative contributions.
> - Changes in the eligible population.
> - Recording limitations.
> - A combination of these.
>
> 6. Preprocessing implications.
>
> For each plausible mechanism, explain the consequences of:
>
> - Keeping the raw observations.
> - Deleting extreme users.
> - Winsorising.
> - Trimming.
> - Using a median.
> - Applying logarithmic or signed transformations.
> - Modelling positive and negative tails separately.
> - Excluding users with no observed changes.
> - Imposing monotonicity.
>
> Explain which quantity each method estimates and whether it
> still answers the assignment's business question.
>
> Use actual numerical examples from Market C.
>
> Do not silently remove extreme users or replace the official
> raw mean.
>
> Final output:
>
> A trajectory and extreme-value mechanism report with plots,
> numerical decompositions, confirmed findings, unresolved
> causes and modelling implications.
>
> ------------------------------------------------------------
> AGENT C — MATHEMATICAL MODELLING AND IDENTIFIABILITY
> ------------------------------------------------------------
>
> Your role is to translate the observed data generating
> mechanisms into defensible mathematical models.
>
> Start from the business estimand and the observable data.
>
> 1. Construct a mathematical description of the process.
>
> Distinguish a hypothetical transaction-level process from
> the discrete cumulative observations actually supplied.
>
> Explain why a model such as:
>
> Delta V_i(t) = sum of Y_ij over N_i(t) events
>
> may be a useful conceptual model but does not imply that
> N_i(t) and the event-level Y_ij are identifiable.
>
> Show which quantities can be estimated from the observed
> horizon differences.
>
> 2. Examine the component decomposition.
>
> For an observed interval, consider:
>
> p = probability of a non-zero net change.
> q = probability of a positive change given a non-zero change.
> m+ = conditional positive magnitude.
> m- = conditional negative magnitude.
>
> Then:
>
> E[Delta V] = p × (q × m+ - (1-q) × m-).
>
> Investigate which components are:
>
> - Reliably estimable.
> - Predictable from early characteristics.
> - Stable across cohorts.
> - Stable across segments.
> - Stable across user ages.
> - Dominated by a small number of users.
> - Too poorly identified to extrapolate.
>
> Distinguish the exact descriptive decomposition from an
> estimator that could improve prediction.
>
> Show mathematically why separately estimating the components
> does not automatically improve the sample mean.
>
> Explain when modelling or borrowing information across
> components might improve prediction and what assumptions
> would be required.
>
> 3. Connect existing candidate models to their implied
> data generating assumptions.
>
> For each of the following, derive the implied expected
> increment and explain what behaviour would support it:
>
> - No growth.
> - Linear growth.
> - Logarithmic growth.
> - Monotonic production extrapolation.
> - Paired increments.
> - Anchored mature-market growth.
> - Behavioural stratification.
> - Two-part or signed hurdle models.
> - Frequency-severity models.
> - Rare-event or jump models.
> - Partial pooling across segments.
>
> For logarithmic growth in particular, investigate whether
> the assumed decline in marginal growth is consistent with
> the observed change frequencies and conditional magnitudes.
>
> Do not equate interval change probability with true event
> frequency.
>
> Do not assume a reduction in observed changes establishes
> true user churn.
>
> For every model, state:
>
> - Target estimand.
> - Mathematical assumptions.
> - Observable supporting evidence.
> - Observable contradictions.
> - Identification limitations.
> - Bias and variance implications.
> - Data needed for estimation.
> - Whether it is defensible with the supplied data.
> - Which existing recommendation it could change.
>
> 4. Investigate the interaction of composition and growth.
>
> Show the distinction between the observed cross-sectional
> curve and a fixed-population trajectory.
>
> For eligible sets A(t) and A(t2), where t2 > t:
>
> Decompose the difference in official means into:
>
> - The change in starting value caused by restricting the
>   population to users mature at t2.
>
> - The subsequent within-user increment among those users.
>
> Examine the interaction with the approximately 13-day
> recording limitation.
>
> Explain how fitting a model to the cross-sectional curve
> could confound acquisition cohort effects with age effects.
>
> Investigate the implications for new-customer LTV.
>
> 5. Determine whether different segments require different
> model families.
>
> Do not assume that every segment needs a unique model.
>
> Determine whether the evidence supports:
>
> - A common growth mechanism with different starting levels.
> - A common conditional mechanism with different user mixtures.
> - Segment-specific growth mechanisms.
> - Explicit tail-risk scenarios.
> - No defensible extrapolation.
>
> Explain where the data cannot distinguish these possibilities.
>
> 6. Evaluate any proposed improvement conservatively.
>
> Review all previously tested candidates before proposing a
> new one.
>
> Do not duplicate E1-E8, X1-X3 or the previous behavioural
> estimation work under different names.
>
> Only propose an additional predictive experiment if the
> mechanism analysis establishes a meaningful new hypothesis
> that could change the assignment's recommendation.
>
> For any proposed experiment, specify:
>
> - The decision it could change.
> - The exact estimator.
> - Its information cutoff.
> - The baseline comparisons.
> - The assumptions.
> - Why previous experiments do not answer it.
> - The expected sample size and statistical power.
> - The failure criterion.
>
> Follow the existing experiment registration and amendment
> rules before any new candidate is run.
>
> It is acceptable to conclude that the mechanistic analysis
> improves interpretation but does not justify a new estimator.
>
> Final output:
>
> A mathematical mechanism-to-model report and a segment-level
> assessment of which model assumptions are defensible,
> unsupported or unidentifiable.
>
> ------------------------------------------------------------
> LEAD RESEARCHER — SYNTHESIS AND IMPLEMENTATION
> ------------------------------------------------------------
>
> You are responsible for turning the three reports into a
> coherent business and statistical explanation.
>
> I do not want three disconnected research reports.
>
> I want a defensible chain of reasoning connecting the raw
> data to the final recommendation.
>
> 1. Independent verification
>
> Independently reproduce the most consequential findings
> from the raw data.
>
> In particular, verify:
>
> - Segment population differences.
> - The most influential user trajectories.
> - The positive and negative increment decompositions.
> - The effect of population composition.
> - The assumptions behind any proposed model.
> - Whether the behavioural findings genuinely provide
>   incremental predictive information.
>
> Challenge any interpretation that is more specific than
> the supplied data allow.
>
> 2. Produce a mechanism-to-decision matrix.
>
> For every major finding, provide:
>
> - Observed fact.
> - Possible generating mechanism.
> - Competing explanation.
> - Supporting evidence.
> - Contradictory evidence.
> - Identification limitation.
> - Preprocessing consequence.
> - Model consequence.
> - Business consequence.
>
> Make the matrix specific to the actual data.
>
> 3. Produce a segment-level explanation.
>
> For each of the eight segments, answer:
>
> - What is unusual about its population?
> - What appears to generate its observed value?
> - How much depends on extreme observations?
> - How much depends on changing cohort composition?
> - Which features have predictive information?
> - Which model assumptions appear reasonable?
> - Which assumptions cannot be supported?
> - What can be extrapolated?
> - What should remain unavailable?
> - What additional data would change the decision?
>
> Do not fabricate a detailed explanation when a segment is
> too small to support one.
>
> 4. Create a reproducible mechanism analysis notebook.
>
> Create:
>
> notebooks/data_generating_process.ipynb
>
> This is an analytical research notebook supporting the
> assignment.
>
> Use the actual supplied data, with numerical results,
> mathematical decompositions and carefully selected plots.
>
> Include:
>
> - Business and population hierarchy.
> - Observable and latent variables.
> - User trajectory examples.
> - Segment population comparisons.
> - Positive and negative value generation.
> - Extreme-user influence.
> - Cohort and maturity effects.
> - Evidence for and against extrapolation assumptions.
> - Implications for model selection.
>
> Use concise English suitable for a professional reviewer.
>
> Avoid unsupported claims about real-world transaction
> behaviour.
>
> 5. Create a separate explanation for me.
>
> Create:
>
> docs/MECHANISM_REVIEW_ZH.md
>
> Write this document in Traditional Chinese.
>
> I have a basic data science background.
>
> Explain the analysis using real Market C numbers and
> simple mathematical reasoning.
>
> For each major conclusion, explain:
>
> - What business question we are answering.
> - What we observe.
> - Why it might happen.
> - What alternative explanations exist.
> - What we can and cannot establish.
> - Why this changes preprocessing or model selection.
> - How I should explain the decision in an interview.
>
> Include the reasoning that connects findings together.
>
> For example, explain how a single extreme user can affect
> the observed mean, the estimated growth rate, the apparent
> cohort effect, bootstrap uncertainty and the final
> extrapolation simultaneously.
>
> Do not reduce this to a generic statistics lesson.
>
> It must explain this specific project's analytical decisions.
>
> 6. Improve the actual submission.
>
> Review whether the current final notebook communicates
> the necessary mechanism-based reasoning.
>
> Revise notebooks/market_c_ltv.ipynb where the new evidence
> materially improves the explanation of a decision.
>
> Keep the final notebook concise.
>
> Prioritise the following narrative:
>
> A. What is the business estimand?
> B. What population is observed?
> C. How is the observed value generated?
> D. Why do segments and users differ?
> E. Which apparent patterns are caused by changing populations
>    or observation limitations?
> F. Which assumptions are required to extrapolate?
> G. What does the validation establish?
> H. What should the business use?
>
> Integrate only the most decision-relevant charts and findings.
>
> Do not automatically include the entire research notebook
> or the Chinese explanation in the submission package.
>
> Keep the written summary within two rendered pages.
>
> 7. Reconsider the final recommendation.
>
> State explicitly whether this research changes:
>
> - An observed value.
> - A recommendation status.
> - An extrapolation assumption.
> - The interpretation of a behavioural finding.
> - The treatment of extreme observations.
> - The role of Markets A and B.
> - A business limitation.
>
> If the existing 37 recommendations remain unchanged,
> explain why the additional research reinforces or qualifies
> that decision.
>
> Do not change a number simply to demonstrate progress.
>
> 8. Verification
>
> Follow the current project rules.
>
> - Use only the supplied data.
> - Use uv and fixed random seeds.
> - Preserve all historical findings and validation outcomes.
> - Do not alter frozen validation rules.
> - Do not silently exclude extreme observations.
> - Respect the official maturity definition.
> - Use settled samples only as specified in the protocol.
> - Never use extrapolated A/B cells as evidence.
> - Never use future behaviour to define early prediction groups.
> - Record all new research and AI prompts appropriately.
> - Run the new research notebook from a clean kernel.
> - Run just test, just run and just package if the final
>   submission is modified.
> - Verify that all quantitative statements agree with the
>   underlying results.
>
> Do not commit, push or publish anything.
>
> ------------------------------------------------------------
> FINAL RESPONSE
> ------------------------------------------------------------
>
> Answer these questions in Traditional Chinese.
>
> 1. What do the acquisition segments actually represent,
>    and what remains unknown about them?
>
> 2. What are the most plausible mechanisms generating the
>    observed VTD trajectories?
>
> 3. What user population differences can we establish?
>
> 4. Are extreme users persistent, unpredictable, heterogeneous
>    or a combination of these?
>
> 5. What can be predicted from early behaviour?
>
> 6. What cannot be predicted reliably, and why?
>
> 7. How much of the apparent curve shape is generated by
>    within-user value changes versus changing population
>    composition?
>
> 8. Which mathematical models have assumptions consistent
>    with the observed evidence?
>
> 9. Which preprocessing decisions are justified by the
>    data generating process?
>
> 10. Should different segments use different models?
>
> 11. Did this research improve or change the actual
>     recommendation?
>
> 12. How should I present the complete reasoning from
>     business problem to final recommendation?
>
> Use actual numbers, short mathematical explanations and
> clear references to the new notebook.
>
> Finish with a concise account of the remaining limitations
> and whether any meaningful analytical work remains.

**Delegation:** three agents. Each received its own section of the prompt word for word, the shared instructions, and the message below. C started after A and B reported.

### Shared instructions

> # Shared instructions for all three agents
>
> Project: <project>. Read `objective.md` in this folder first (the research question and the nine-step reasoning structure), then AGENTS.md, docs/ASSIGNMENT_BRIEF.md and docs/DATA_DICTIONARY.md. Your own section of the user's prompt is quoted verbatim in `A.md`, `B.md` or `C.md`.
>
> ## Already established: cite it, don't redo it
> - Values stop ~13 days early (ws1 F1, ws2 1). Small values sit on a round-amount grid times a daily unit (ws2 2).
> - Heavy two-sided tails, few users decide each mean (ws1 F2-F5, ws3 F1-F2).
> - 57% never change after D7; the share changing falls slowly; change size has no clear trend (ws2 3).
> - Activity persists and depends on recency (ws2 4; behaviour_validation claim 5: neither fixed types nor one-step momentum fits alone).
> - Early change count predicts later activity and log size, not mean net growth. Detection limit 126 VTD pooled (behaviour_*).
> - Own-share stratification and p x m return the plain mean (behaviour_estimators 1, 4).
> - Aurora official vs fixed cohort vs chained steps (final_review_b). Dune after D210 (final_review_c).
> - Markets A/B: no measurable gain over Market C's own curve; curves are smoothed and can't fall (agent_b, final_review_b).
> - Tested and not adopted: flat, log, sqrt, activity, linear, production, activity_winsor, anchored A/B, paired chain, post-stratification, tail borrowing.
>
> ## Rules
> - Supplied data only. No web. Nothing published. `data/` is read-only.
> - Eligible means `days_observed >= h`. Settled means `>= h + 13`; use it for paired changes and show the official version beside it when it matters. Never read later columns as outcomes.
> - Never drop, cap or alter a user silently. Groups use early values only.
> - Extrapolated A/B cells are never evidence. A/B evidence needs `observed` and 500 FTDs.
> - Don't change `research/validation.py`, existing results, tests, documents, notebooks or anyone else's files. Don't commit.
> - No new predictive candidate may be run. Propose one only in the form the prompt asks for.
> - Label claims **established**, **supported**, **hypothesis** or **not identifiable**. A test that doesn't reject is not support: state its power or width.
> - Separate identities, associations, predictions and causes. No words for betting, deposits, cash-outs, churn or engagement as facts; only as labelled latent possibilities.
> - Intervals: user-level bootstrap, seed 20261219, 90%. Say they are probably too narrow.
> - Code: `uv run python`, polars + numpy, reuse `research/common.py`. Whole script under 60 seconds. Split long work into parallel parts; at most 3 processes.
>
> ## Deliver
> - `research/mechanism_<x>.py`, `results/mechanism_<x>_*.csv` (tidy, few, documented), `research/mechanism_<x>_findings.md`.
> - Findings: at most 2,500 words, plain English, the answer first, tables over prose. For each major finding use the nine steps in compact form. Include exact numbers with n and interval.
> - End with: what would change a recommendation (if anything), what stays unidentified, and the strongest argument against your own conclusions.
> - Your final message: at most 400 words, with the five findings that matter most, each with its number and the CSV that holds it.

### Mechanism A: segments and populations

> You are research Agent A for a take-home assignment. Work alone; do not spawn agents. Agent B works in parallel on user trajectories, so don't cover that.
>
> Read, in this order, in <scratch>/round8/: `shared.md` (rules, what is already established, deliverables), `objective.md`, and `A.md` (your task, quoted verbatim from the user). Follow them. Use file suffix `a`.
>
> Lead's emphasis:
> 1. Use one common comparison design: settled users at D30, D60 and D120 (same age window for all segments), and show what happens if unequal maturity is ignored.
> 2. For H3, run a label-permutation test across segments on several statistics (body and tail separately: share changing, median, clipped mean, raw mean, loss share), with multiplicity correction and a statement of power. The key question is which differences are distinguishable from noise, and which are only apparent.
> 3. For the composition split, use the existing early groups (number of changed intervals D7-D30; early movement thirds among changers). Do a two-way (mix / within-group) decomposition of each segment's gap to the four-segment pooled reference, for mean net change and for mean VTD, with bootstrap intervals, and repeat without the top user to show tail sensitivity. Also test one alternative grouping.
> 4. Include small segments (ember, fjord, grove, harbor) descriptively, with n.
> 5. For transfer, build a short table: condition needed / can it be examined with A/B aggregates / what it shows.
> Keep the script under 60 seconds.

### Mechanism B: trajectories and extremes

> You are research Agent B for a take-home assignment. Work alone; do not spawn agents. Agent A works in parallel on segment populations, so don't cover that.
>
> Read, in this order, in <scratch>/round8/: `shared.md` (rules, what is already established, deliverables), `objective.md`, and `B.md` (your task, quoted verbatim from the user). Follow them. Use file suffix `b`.
>
> Lead's emphasis:
> 1. The audit table: every user beyond 5,000 in absolute VTD while eligible (8 expected; check), plus the most influential user of each of the 43 cells with 500 eligible users (deduplicated). Give case labels (Case 1, 2, ...) with a private mapping to user_id kept in the CSV. Include, for each, the percentile rank of its early movement and level among same-segment users at D30, and whether it became extreme before or after D30. For "could it have been detected", report how many other users looked at least as extreme at that cutoff (the false-alarm count).
> 2. Signed decomposition per segment and interval: paired eligible users, settled as main and official beside it. Report p+, p-, p0, m+, m-, net, net per day; the part from |change| >= 1,000 and the rest; and the identity check. Interval lengths differ (7, 6, 10, 10, 10, 10, 30...), and a longer window catches more changes: compare slowing only over equal windows (30-day windows D30-60, 60-90, 90-120, 120-150, 150-180) in a FIXED cohort settled at the window end, then attribute the change in net growth to p+, p-, m+, m- with bootstrap intervals. Say clearly whether slowing is established in frequency, in size, or neither.
> 3. Pattern prevalence with denominators: early ordinary then extreme; early high then stays; early high then reverses; no early change but high initial value; concentrated in one interval. Thresholds from early data or from existing definitions, plus one sensitivity.
> 4. Preprocessing: for raw, delete top user, winsorise 0.5%, trim, median, signed log mean, exclude unchanged users, running maximum, give actual Market C numbers for several cells (include aurora D120, borealis D150, cobalt D150, dune D210), and total value implied (mean x users) against the true total.
> 5. Save PNG plots under results/mechanism_b_figures only if you need them for your own checks; the notebook will redraw them from your CSVs, so save the tidy trajectory data (eligible horizons only).
> Keep the script under 60 seconds.

### Mechanism C: maths and identifiability

> You are research Agent C for a take-home assignment. Work alone; do not spawn agents. Agents A and B have finished.
>
> Read, in this order, in <scratch>/round8/: `shared.md` (rules, what is established, deliverables), `objective.md`, and `C.md` (your task, quoted verbatim from the user). Then in the project (<project>): research/ws3_findings.md, research/behaviour_estimators_findings.md, PROTOCOL.md sections 2-6 and 10-11, experiments.md (E1-E8, X1-X3), research/models.py, research/recommend.py; then research/mechanism_a_findings.md and research/mechanism_b_findings.md. Use file suffix `c`.
>
> Lead's emphasis:
> 1. Review the old mathematics first, then challenge A and B: name at least two claims in each that you checked and whether they hold, with your own numbers.
> 2. Log growth is the main target. For growth k*ln(h), the mean change in [a,b] is k*ln(b/a), so relative to D30-60 the four later 30-day windows should be 0.58, 0.42, 0.32, 0.26. Compare in fixed cohorts with (i) net change, (ii) share changing, (iii) gain frequency and size, for aurora and dune, and do the same for flat, linear-after-D60 and sqrt. The lead's quick look: aurora net 1.00, 0.23, 0.35, 0.32; share changing 1.00, 0.73, 0.67, 0.62. So frequency alone falls MORE slowly than log. Derive what size and sign balance must do for log to hold, and say whether the data show that or cannot tell. B also notes 'early burst then steady growth' fits aurora as well: quantify how far apart these shapes are at D210, D240, D270 from today's level, and how many users would be needed to separate them (power). This is description and power only, NOT a new candidate: do not produce a new recommended value or score it against backtests.
> 3. Component table (p, q, m+, m-): for each, estimable / predictable early / stable over cohorts, segments, ages / dominated by few / too weak to extrapolate, with a number each.
> 4. Composition identity for every segment and step up to the last supported horizon (official and settled): mean(t2) - mean(t) = within-user change + change in who is counted. Include the total over the curve. Then show by a small worked example or simulation how fitting log or a line to the official curve, versus to same-user steps, changes the fitted growth; say what it means for new customers and how the 13-day lag enters.
> 5. Model table: all eleven models in the prompt, one row each, with the columns requested. Keep cells short.
> 6. Segment verdicts: which of the five options in item 5 of the prompt applies to each of the eight segments. Test the 'common growth mechanism, different levels' idea with power stated.
> 7. If you think an additional predictive experiment is warranted, write it in the required form. If not, say plainly why not. Don't run it.
> Keep the script under 60 seconds.

**Output used:** `notebooks/data_generating_process.ipynb`, `docs/MECHANISM_REVIEW_ZH.md`, and the revised final notebook and summary.

**Checks**
- The lead wrote a separate script from the raw file before reading the reports. It matched on the eight extreme users, the gain and loss split, the mix split, the composition split and the growth-rate comparison.
- The research notebook computes most figures itself and asserts that each split adds up.
- All earlier results files were compared by checksum and are unchanged.

**Corrected**
- C reported gain or loss as unpredictable. It had tested one feature; change count gives AUC 0.61.
- A suggested saying aurora grows like Market B. C's longer window and the lead's check did not support it.
- B's statement that losses become rarer holds in aurora, not in dune.

**Suggestions not followed**
- No new growth model or experiment.
- The research notebook and the Chinese explanation stay outside the submission package.

## 9. Supplementary report (Codex)

**Prompt, English translation** — The preceding DGP review was supplied as context.

> Here are the results returned after running the prompt. Use these results to prepare a more complete report following my original reasoning and structure.

**Output and checks** — Compared the original Chinese report with the DGP notebook, population decomposition, test scores and final recommendation CSV. Checked the five status counts and links.

**Corrections** — Distinguished winsorisation from trimming, changes in acquisition mix from changes within dune, and multiple effects of one user from duplicate records. No recommendation changed.

## 10. Final submission integration (Codex)

**Prompt, English translation**

> Compare the final notebook and summary with this report. Do they present its reasoning and key findings? If anything is missing, update them directly. Include your report in the final submission as well.

**Changes and checks** — Recomputed the aurora gap in the main notebook (21.71 = 0.39 + 21.32), compared behavioural scores with the validation table and ran both notebooks. Clarified which users enter each comparison and how capping changes the business conclusion. Added the report and supporting analysis to the package. Replaced the case ID lookup with labels computed from eligible observations.

## 11. Language and disclosure review (Codex)

**Prompt, English translation**

> All records should be in English. I recall that AI_PROMPTS.md or another original document asks me to write something. Please explain what I should write.

**Output and checks** — Reviewed the AI-use and deliverable sections of the assignment brief. Labelled translated requests, corrected the tool attribution and provided the English report in `docs/MARKET_C_REPORT.md`. The original Chinese working copy remains outside the submission. The brief asks for a prompt record and explains the importance of validation. It does not prescribe a separate personal statement.

## 12. Personal review and decision examples (Codex)

**Prompt, English translation**

> Include both sections. I endorse the information in both.

**Output and checks** — The author endorsed the personal account and the six examples. Codex integrated both at the start of this record, including the responsibility statement, and consolidated the earlier overview to avoid repetition.
