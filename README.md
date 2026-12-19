# Market C: Value to Date curves

**The task.** Recommend the average cumulative value per user for eight segments of a new market, at 17 horizons from D7 to D360, or explain why a value can't be given. The brief is in `docs/ASSIGNMENT_BRIEF.md`.

## Read first
1. `docs/SUMMARY.pdf`: two-page summary for decision makers (source: `docs/SUMMARY.md`).
2. `notebooks/market_c_ltv.ipynb`: the analysis, with saved output.
3. `results/recommendation.csv`: **the final table**, all 136 values.
4. `docs/AI_PROMPTS.md`: the AI prompt record.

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

## Historical research
The full repository also holds earlier work. None of it is needed, and some values in it are superseded: `exploration.ipynb`, `modeling.ipynb`, `decision_review.ipynb`, `note.md`, `experiments.md` and the agent reports in `research/`.
