set shell := ["bash", "-euo", "pipefail", "-c"]

notebook := "notebooks/market_c_ltv.ipynb"

default:
    @just --list

# Create or update the locked environment
setup:
    uv sync --locked

# Verify the supplied data is unmodified
check-data:
    @printf '%s  %s\n' \
        3c89cf89698016a385d4b13edce0289df4728332e9bc04aec87a8a01a1f6a98f data/market_c_user_level.parquet \
        6821aa2829e1f715dc60716e4f1ebaf9469c5049f1795eb0e85eb66780577646 data/markets_ab_reference_curves.parquet \
        | shasum -a 256 -c -

# Open JupyterLab
lab: setup
    uv run jupyter lab

# Execute the exploratory notebook in place (about 20 seconds)
explore: setup check-data
    uv run jupyter nbconvert --to notebook --execute --inplace notebooks/exploration.ipynb

# Execute the final notebook top to bottom, in place (created after the model review)
run: setup check-data
    uv run jupyter nbconvert --to notebook --execute --inplace {{notebook}}

# Run the acceptance suite
test: setup check-data
    uv run pytest -q tests

# Execute the modelling and validation notebook in place (about 20 seconds)
model: setup check-data
    uv run jupyter nbconvert --to notebook --execute --inplace notebooks/modeling.ipynb

# Run every backtest, then classify all 136 cells
backtest: setup check-data
    uv run python research/backtest.py
    uv run python research/classify.py

# Build the 136-cell recommendation, then execute the decision review notebook
recommend: setup check-data
    uv run python research/recommend.py
    uv run jupyter nbconvert --to notebook --execute --inplace notebooks/decision_review.ipynb
