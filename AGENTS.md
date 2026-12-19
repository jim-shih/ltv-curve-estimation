# Project rules

Read `OBJECTIVE.md` (what) and `PROTOCOL.md` (how) before changing any analysis.
The source of truth for requirements is `docs/ASSIGNMENT_BRIEF.md` and `docs/DATA_DICTIONARY.md`.

## Commands
- `just setup`: sync the locked environment. Use `uv` only (`uv add`, `uv run`).
- `just check-data`: verify data checksums.
- `just lab`: JupyterLab.
- `just explore`: execute `notebooks/exploration.ipynb` from a clean kernel.
- `just backtest`: rerun every experiment and reclassify all cells into `results/`.
- `just model`: execute `notebooks/modeling.ipynb` from a clean kernel.
- `just recommend`: rebuild `results/recommendation.csv`.
- `just test`: acceptance suite. It must pass before any commit.
- `just rebuild`: rebuild the saved tables the final notebook reads.
- `just package`: render the summary PDF and build the submission in `dist/`.
- `just run`: rebuild the table and execute the final notebook.

## Data
- `data/` is read-only. Use only the supplied data.
- A user contributes to Dn only if `days_observed >= n`. Later columns hold carried-forward or partial values; never read them as outcomes.
- Recorded values stop about 13 days before the snapshot. The cause is unconfirmed. Headline values use the assignment's rule, `days_observed >= n`; *settled* users (`>= n + 13`) are a sensitivity and are used inside the backtests.
- Negative VTD is valid. Never drop an extreme user silently.
- In the A/B file, `observed` does not mean supported: also check `ftd_count >= 500`. All A/B values are already smoothed.
- `extrapolated` A/B cells are model output. Never use them as evidence or as backtest truth.

## Reasoning
- Follow Observation → DGP → Hypothesis → Implication → Model → Falsification.
- Label each claim **established** (checked in the data), **hypothesis** or **assumption**.
- Failing to reject a hypothesis is not support for it; the tails leave tests with little power.
- Report results that go against the preferred method.
- Change a threshold or method only through the amendment log in `PROTOCOL.md`, with the reason.
- Prefer the simpler method when evidence does not separate the candidates. A blank is a valid answer.

## Validation
- `RULES` in `research/validation.py` is frozen; a test checks its fingerprint. Do not edit it to change an outcome.
- Every new candidate counts as another look at the same data. Log it in `experiments.md` before running it.
- Say "not adopted" or "rejected by the bias test", not "falsified" or "wrong".

## Research code
- `research/common.py` holds shared loading and eligibility rules. `ws1_`, `ws2_` and `ws3_` files belong to the three workstreams.
- `note.md` is the combined record. Where it differs from a `research/ws*_findings.md` file, `note.md` is correct.

## Recommendations
- `research/recommend.py` applies `PROTOCOL.md` section 11. `results/recommendation.csv` is current; `results/reliability_map.csv` is the earlier, stricter map.
- Use the five status names in section 11. Only observed means are recommended. Never call a case a forecast.
- `notebooks/decision_review.ipynb` is an earlier draft kept as a record; it does not run on current code.
- VTD is not betting volume, a negative value is not a cash-out, and a value change is not engagement.

## Mechanism research
- The submission includes `notebooks/data_generating_process.ipynb` and `docs/MARKET_C_REPORT.md`. Keep `docs/MECHANISM_REVIEW_ZH.md` outside the package.
- `just mechanism` reruns the three analyses and the notebook.

## Deliverables
- Exploration: `notebooks/exploration.ipynb`.
- Notebook: `notebooks/market_c_ltv.ipynb`. Fix random seeds; it must pass `just run`.
- Summary: `docs/SUMMARY.md`, at most two pages.
- AI record: `docs/AI_PROMPTS.md`. Log each prompt, how its output was checked, and what was corrected.
