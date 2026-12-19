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
