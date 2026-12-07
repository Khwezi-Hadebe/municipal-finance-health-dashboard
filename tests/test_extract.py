from pathlib import Path

import httpx
import pandas as pd
import pytest

from munifin.ingest.client import MunicipalMoneyClient
from munifin.ingest.datasets import DATASETS, dataset_by_name
from munifin.ingest.extract import build_cuts, cells_to_frame, extract_dataset


def test_build_cuts_adds_metros_years_and_dataset_filters() -> None:
    cuts = build_cuts(dataset_by_name("income_expenditure"), ["CPT"], [2024, 2025])

    assert cuts["demarcation.code"] == ["CPT"]
    assert cuts["financial_year_end.year"] == [2024, 2025]
    assert cuts["period_length.length"] == ["year"]
    assert "financial_period.period" not in cuts


def test_year_end_datasets_keep_june_and_the_annual_period() -> None:
    cuts = build_cuts(dataset_by_name("aged_debtors"), ["CPT"], [2024, 2025])

    assert cuts["financial_period.period"] == [12, 2024, 2025]


def test_dataset_names_are_unique() -> None:
    names = [dataset.name for dataset in DATASETS]
    assert len(names) == len(set(names))


def test_unknown_dataset_name_raises() -> None:
    with pytest.raises(KeyError):
        dataset_by_name("budget_speeches")


def test_cells_to_frame_uses_snake_case_columns() -> None:
    cells = [
        {
            "demarcation.code": "CPT",
            "financial_year_end.year": 2024,
            "item.code": "irregular",
            "_count": 1,
            "amount.sum": 634262000.0,
        }
    ]

    frame = cells_to_frame(cells, dataset_by_name("uifw_expenditure"))

    assert list(frame.columns) == [
        "demarcation_code",
        "financial_year_end_year",
        "item_code",
        "amount",
    ]


def test_cells_to_frame_handles_an_empty_response() -> None:
    frame = cells_to_frame([], dataset_by_name("uifw_expenditure"))

    assert frame.empty
    assert "demarcation_code" in frame.columns


def test_extract_dataset_writes_parquet(tmp_path: Path) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        cells = [{"demarcation.code": "CPT", "financial_year_end.year": 2024, "amount.sum": 1.0}]
        return httpx.Response(200, json={"status": "ok", "cells": cells, "total_cell_count": 1})

    with MunicipalMoneyClient("https://api.test", transport=httpx.MockTransport(handler)) as api:
        path = extract_dataset(api, dataset_by_name("uifw_expenditure"), ["CPT"], [2024], tmp_path)

    assert path == tmp_path / "uifw_expenditure.parquet"
    assert pd.read_parquet(path)["amount"].tolist() == [1.0]
