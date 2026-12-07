"""Download each dataset for the metros and years in scope, and save it as Parquet."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from munifin.ingest.client import Cell, CutValue, MunicipalMoneyClient
from munifin.ingest.datasets import DATASETS, Dataset

log = logging.getLogger(__name__)

METRO_FIELD = "demarcation.code"
YEAR_FIELD = "financial_year_end.year"
PERIOD_FIELD = "financial_period.period"
JUNE_PERIOD = 12  # municipal financial years run July to June, so period 12 is year end


def build_cuts(
    dataset: Dataset, metro_codes: list[str], years: list[int]
) -> dict[str, list[CutValue]]:
    """Restrict a dataset to the metros and years in scope, plus its own filters."""
    cuts: dict[str, list[CutValue]] = {
        METRO_FIELD: list(metro_codes),
        YEAR_FIELD: list(years),
        **dataset.extra_cuts,
    }
    if dataset.year_end_periods_only:
        # Annual rows carry the year as their period; monthly rows carry 1 to 12.
        cuts[PERIOD_FIELD] = [JUNE_PERIOD, *years]
    return cuts


def cells_to_frame(cells: list[Cell], dataset: Dataset) -> pd.DataFrame:
    """Flatten API cells into a tidy frame with snake_case column names.

    `demarcation.code` becomes `demarcation_code` and `amount.sum` becomes
    `amount`, so the SQL layer does not need quoted identifiers.
    """
    frame = pd.DataFrame(cells)
    if frame.empty:
        frame = pd.DataFrame(columns=list(dataset.drilldown))
    frame = frame.drop(columns=["_count"], errors="ignore")
    frame.columns = [_clean_column(column) for column in frame.columns]
    return frame


def _clean_column(column: str) -> str:
    column = column.removesuffix(".sum")
    return column.replace(".", "_")


def extract_dataset(
    client: MunicipalMoneyClient,
    dataset: Dataset,
    metro_codes: list[str],
    years: list[int],
    raw_dir: Path,
) -> Path:
    """Fetch one dataset and write it to `raw_dir/<name>.parquet`."""
    cells = client.aggregate(
        cube=dataset.cube,
        drilldown=dataset.drilldown,
        cuts=build_cuts(dataset, metro_codes, years),
    )
    frame = cells_to_frame(cells, dataset)
    raw_dir.mkdir(parents=True, exist_ok=True)
    path = raw_dir / f"{dataset.name}.parquet"
    frame.to_parquet(path, index=False)
    log.info("%-20s %6d rows -> %s", dataset.name, len(frame), path)
    return path


def extract_all(
    client: MunicipalMoneyClient,
    metro_codes: list[str],
    years: list[int],
    raw_dir: Path,
    datasets: tuple[Dataset, ...] = DATASETS,
) -> list[Path]:
    """Fetch every dataset. Fails fast so a partial download is never mistaken for a full one."""
    return [extract_dataset(client, dataset, metro_codes, years, raw_dir) for dataset in datasets]
