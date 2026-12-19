# Market C: Value to Date curves

**The task.** Recommend the average cumulative value per user for eight segments of a new market, at 17 horizons from D7 to D360, or explain why a value can't be given. The brief is in `docs/ASSIGNMENT_BRIEF.md`.

## Read first
1. `docs/SUMMARY.pdf`: two-page summary for decision makers (source: `docs/SUMMARY.md`).
2. `notebooks/market_c_ltv.ipynb`: the analysis, with saved output.
3. `results/recommendation.csv`: **the final table**, all 136 cells. A recommended value is a historical reference, not a forecast; the summary explains the rules.
4. [Full analytical report](docs/MARKET_C_REPORT.md) connects the business question, user trajectories, model assumptions and decisions.
5. [Supporting notebook](notebooks/data_generating_process.ipynb) reproduces the population, change and extreme-user diagnostics.
6. `docs/AI_PROMPTS.md` records the AI prompts and checks.

## Set up
You need [uv](https://docs.astral.sh/uv/) and internet access for the first install. The supplied data is not included. Put both files here:

```
data/market_c_user_level.parquet
data/markets_ab_reference_curves.parquet
```

The notebook checks that they are the original files.

## Reproduce

Run these from the project folder.

**1. Final result (under a minute).** Rebuilds the table from raw data, then runs the notebook and tests.
```
uv sync --locked
uv run python research/recommend.py
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/market_c_ltv.ipynb
uv run pytest -q tests/test_recommendation.py tests/test_deliverables.py
```

**2. Past tests and behaviour tables too (about two more minutes).** Run these before step 1 if `results/` is missing.
```
mkdir -p results
uv run python research/backtest.py
uv run python research/agent_b.py
uv run python research/audit_a.py
uv run python research/behaviour_features.py
```

## What depends on saved results
- **Every recommended value, range and case** is computed from raw data.
- The notebook reads four saved tables for past tests and user behaviour: `e1_summary`, `e1_cells`, `x1_anchored` and `behaviour_groups`. Step 2 rebuilds them.
- `audit_production.csv` is a separate check used only by the tests. Step 2 rebuilds it too.

## Optional evidence for the analytical report

The package includes the cited tables. To regenerate them and run the supporting notebook, run these commands from the project root after setup, before executing notebooks if starting with an empty results folder.

```
uv run python research/mechanism_a.py
uv run python research/mechanism_b.py
uv run python research/mechanism_c.py
uv run python -c "from research.behaviour_validation import out_of_sample; out_of_sample().write_csv('results/validation_out_of_sample.csv', float_precision=4)"
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/data_generating_process.ipynb
```

## Historical research
The full repository (not this package) also holds supporting and earlier work. None of it is needed, and some values in the earlier files are superseded: `exploration.ipynb`, `modeling.ipynb`, `decision_review.ipynb`, `note.md`, `experiments.md` and the agent reports in `research/`.
