# AI prompt record

Tool: Claude Code (Claude Opus 5.5). Prompts are verbatim. Each entry says what the output was used for, how it was checked, and what was corrected.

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

> You are the independent validator for a customer-value (VTD) forecasting study in /Users/jimshih/Developer/Scripts/Personal/OpenNetTakeHome. Reimplement the backtest from this specification, then compare with the lead's numbers. Work directly; do not delegate.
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
> Rules: write only research/independent_check.py and results/independent_*.csv; scratch files go in /private/tmp/claude-501/s/091096256072/scratchpad/validator/. Do not edit other files, use git, install packages or publish anything. Run Python with `uv run python` from the project root. Keep each script under about a minute and use at most 3 processes. Seed everything.
>
> Final reply, concise: agreement table, confirmed defects with file:line and their effect on conclusions, test gaps, the level-error ranking, and anything you could not check. Separate confirmed defects from suspicions.

### Red-team the model conclusions

> You are the red-team analyst for a customer-value (VTD) forecasting study in /Users/jimshih/Developer/Scripts/Personal/OpenNetTakeHome. Try to break the lead's conclusions with evidence. Work directly; do not delegate.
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
> Rules: write only research/redteam.py and research/redteam_findings.md; scratch files go in /private/tmp/claude-501/s/091096256072/scratchpad/redteam/. Do not edit other files, use git, install packages or publish anything. Run Python from the project root with `uv run python`. Keep each script under about a minute and use at most 3 processes. Seed everything. Never remove users from an estimate except as a stated sensitivity.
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

> You are Agent A, an independent auditor. Project: /Users/jimshih/Developer/Scripts/Personal/OpenNetTakeHome, a take-home assignment on cumulative Value to Date (VTD) curves for a new market. Work directly; do not delegate.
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
> Rules: write only research/audit_a.py, research/audit_a_findings.md, results/audit_official.csv and results/audit_production.csv. Scratch work goes in /private/tmp/claude-501/s/091096256072/scratchpad/agentA/. Do not edit other files, use git, install packages, publish anything, or run new modelling experiments. Run Python from the project root with `uv run python`; keep scripts under a minute.
>
> Final reply, concise: agreement with the existing official numbers; compliance table; numbered discrepancies with file:line and consequence, confirmed ones separate from suspicions; the production-style baseline for the four segments that have enough history; anything you could not check.

### Agent B: segment recommendations and references

> You are Agent B. Project: /Users/jimshih/Developer/Scripts/Personal/OpenNetTakeHome, a take-home assignment on cumulative Value to Date (VTD) curves for Market C through D360, with Markets A and B as mature references. Work directly; do not delegate.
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
> Rules: use only the supplied data, with no outside market knowledge. Keep the estimand as the raw mean VTD per user; never drop users except as a labelled sensitivity. Write only research/agent_b.py, research/agent_b_findings.md, results/x1_anchored.csv, results/x2_small_segments.csv and results/agent_b_proposals.csv. Scratch work goes in /private/tmp/claude-501/s/091096256072/scratchpad/agentB/. Do not edit other files, use git, install packages or publish anything. Seed everything, run from the project root with `uv run python`, and keep each script under a minute with at most 3 processes.
>
> Final reply, concise: X1 and X2 results against their falsification criteria, the segment-by-segment proposal with numbers at key horizons, the strongest argument against your own proposal, and what you could not determine.

### Agent C: reliability and decision challenge

> You are Agent C, the decision challenger. Project: /Users/jimshih/Developer/Scripts/Personal/OpenNetTakeHome, a take-home assignment on cumulative Value to Date (VTD) curves for Market C. Work directly; do not delegate.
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
> Rules: use only the supplied data. Keep the estimand as the raw mean VTD per user; no user leaves an estimate except as a labelled sensitivity. Do not weaken the frozen adoption rules or run additional model comparisons. Write only research/agent_c.py, research/agent_c_findings.md and results/x3_lag_effect.csv. Scratch work goes in /private/tmp/claude-501/s/091096256072/scratchpad/agentC/. Do not edit other files, use git, install packages or publish anything. Seed everything, run from the project root with `uv run python`, and keep each script under a minute with at most 3 processes.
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
