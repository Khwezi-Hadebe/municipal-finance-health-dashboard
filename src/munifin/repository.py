"""Read the mart tables. Used by the dashboard and the report, never writes."""

from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd


class WarehouseNotBuiltError(FileNotFoundError):
    """The DuckDB file does not exist yet."""


def load_metro_year(db_path: Path) -> pd.DataFrame:
    """One row per metro and financial year with every indicator (see 02_marts.sql)."""
    if not db_path.exists():
        raise WarehouseNotBuiltError(
            f"{db_path} not found. Run `make ingest build` to download the data and build it."
        )
    with duckdb.connect(str(db_path), read_only=True) as con:
        return con.execute(
            "select * from marts.metro_year order by metro_code, financial_year"
        ).df()
