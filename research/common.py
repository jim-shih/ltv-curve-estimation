"""Shared loading and eligibility rules. Every workstream uses these."""
from pathlib import Path

import numpy as np
import polars as pl

ROOT = Path(__file__).resolve().parents[1]
SEED = 20261219
THRESHOLD = 500
HORIZONS = [7, 14, 20, 30, 40, 50, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330, 360]
SEGMENTS = ["aurora", "borealis", "cobalt", "dune", "ember", "fjord", "grove", "harbor"]


def load_c() -> pl.DataFrame:
    """Market C users, short segment names, immature values set to null."""
    df = pl.read_parquet(ROOT / "data/market_c_user_level.parquet")
    return df.with_columns(
        pl.col("segment").str.strip_prefix("segment_"),
        *[
            pl.when(pl.col("days_observed") >= h).then(pl.col(f"vtd_d{h}")).alias(f"vtd_d{h}")
            for h in HORIZONS
        ],
    )


def load_ref() -> pl.DataFrame:
    """A/B curves; `supported` = observed and at least THRESHOLD FTDs."""
    return pl.read_parquet(ROOT / "data/markets_ab_reference_curves.parquet").with_columns(
        pl.col("segment").str.strip_prefix("segment_"),
        supported=((pl.col("value_type") == "observed") & (pl.col("ftd_count") >= THRESHOLD)).fill_null(False),
    )


def values(df: pl.DataFrame, segment: str, horizon: int) -> np.ndarray:
    """Mature users' VTD for one cell."""
    return df.filter(pl.col("segment") == segment)[f"vtd_d{horizon}"].drop_nulls().to_numpy()
