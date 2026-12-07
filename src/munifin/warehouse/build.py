"""Load the raw Parquet extracts into DuckDB and build the staging views and mart tables."""

from __future__ import annotations

import logging
from importlib import resources
from pathlib import Path

import duckdb
import pandas as pd

from munifin.ingest.datasets import DATASETS
from munifin.metros import METROS

log = logging.getLogger(__name__)

SQL_FILES = ("01_staging.sql", "02_marts.sql")


def load_raw(con: duckdb.DuckDBPyConnection, raw_dir: Path) -> None:
    """Copy each raw Parquet file into a `raw.<dataset>` table."""
    con.execute("create schema if not exists raw")
    for dataset in DATASETS:
        path = raw_dir / f"{dataset.name}.parquet"
        if not path.exists():
            raise FileNotFoundError(f"{path} is missing. Run `make ingest` first.")
        con.execute(
            f"create or replace table raw.{dataset.name} as select * from read_parquet(?)",
            [str(path)],
        )


def load_dimensions(con: duckdb.DuckDBPyConnection, years: list[int]) -> None:
    """Create the metro and year dimensions so every metro gets a row for every year."""
    con.execute("create schema if not exists marts")
    metros = pd.DataFrame(
        {
            "metro_code": [m.code for m in METROS],
            "metro_name": [m.name for m in METROS],
            "short_name": [m.short_name for m in METROS],
            "province": [m.province for m in METROS],
        }
    )
    year_frame = pd.DataFrame({"financial_year": years})
    con.register("metros_frame", metros)
    con.register("years_frame", year_frame)
    con.execute("create or replace table marts.dim_metro as select * from metros_frame")
    con.execute("create or replace table marts.dim_year as select * from years_frame")
    con.unregister("metros_frame")
    con.unregister("years_frame")


def run_models(con: duckdb.DuckDBPyConnection) -> None:
    """Run the SQL model files in order."""
    sql_dir = resources.files("munifin.warehouse") / "sql"
    for name in SQL_FILES:
        con.execute((sql_dir / name).read_text())


def build_warehouse(db_path: Path, raw_dir: Path, years: list[int]) -> None:
    """Rebuild the whole DuckDB database from the raw extracts."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as con:
        load_raw(con, raw_dir)
        load_dimensions(con, years)
        run_models(con)
        rows = con.execute("select count(*) from marts.metro_year").fetchone()
    log.info("Built %s (marts.metro_year: %s rows)", db_path, rows[0] if rows else 0)
