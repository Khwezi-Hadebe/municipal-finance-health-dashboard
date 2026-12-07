"""A tiny, hand-checked set of raw extracts for testing the SQL models.

Two metros, one year (2024). The expected numbers in the tests are worked out by hand
from the values below.
"""

from pathlib import Path

import duckdb
import pandas as pd
import pytest

from munifin.warehouse.build import build_warehouse

YEAR = 2024


def _income_expenditure() -> pd.DataFrame:
    rows = [
        # CPT audited: billed = 100 + 300 = 400, revenue = 450, opex = 400.
        ("CPT", "AUDA", "0200", "Property rates", 100.0),
        ("CPT", "AUDA", "0300", "Service charges - Electricity", 300.0),
        ("CPT", "AUDA", "1600", "Operational Revenue", 50.0),
        ("CPT", "AUDA", "2900", "Total Revenue", 450.0),  # subtotal, must not be double counted
        ("CPT", "AUDA", "3100", "Employee related costs", 120.0),
        ("CPT", "AUDA", "3300", "Bulk purchases - electricity", 100.0),
        ("CPT", "AUDA", "3800", "Contracted services", 40.0),
        ("CPT", "AUDA", "4100", "Operational Cost", 140.0),
        ("CPT", "AUDA", "4400", "Total Expenditure", 400.0),  # subtotal
        ("CPT", "ADJB", "3100", "Employee related costs", 500.0),
        ("CPT", "ORGB", "3100", "Employee related costs", 450.0),
        # NMA has only an original budget, so that is used.
        ("NMA", "AUDA", "0200", "Property rates", 50.0),
        ("NMA", "AUDA", "3100", "Employee related costs", 100.0),
        ("NMA", "ORGB", "3100", "Employee related costs", 200.0),
    ]
    frame = pd.DataFrame(
        rows,
        columns=["demarcation_code", "amount_type_code", "item_code", "item_label", "amount"],
    )
    frame.insert(1, "financial_year_end_year", YEAR)
    return frame


def _capital() -> pd.DataFrame:
    rows = [
        ("CPT", "AUDA", "NEW", 60.0),
        ("CPT", "AUDA", "RENEWAL", 20.0),
        ("CPT", "AUDA", "DEPRECIATION", 999.0),  # not capital spending
        ("CPT", "AUDA", "REPAIR_MNT", 999.0),  # not capital spending
        ("CPT", "ADJB", "NEW", 100.0),
    ]
    frame = pd.DataFrame(
        rows, columns=["demarcation_code", "amount_type_code", "capital_type_code", "amount"]
    )
    frame.insert(1, "financial_year_end_year", YEAR)
    return frame


def _cash_flow() -> pd.DataFrame:
    rows = [
        ("CPT", "AUDA", "0120", "Property rates", 100.0),
        ("CPT", "AUDA", "0130", "Service charges", 290.0),
        ("CPT", "AUDA", "0140", "Other revenue", 999.0),  # not from ratepayers
    ]
    frame = pd.DataFrame(
        rows, columns=["demarcation_code", "amount_type_code", "item_code", "item_label", "amount"]
    )
    frame.insert(1, "financial_year_end_year", YEAR)
    return frame


def _uifw() -> pd.DataFrame:
    rows = [("CPT", "irregular", 40.0), ("CPT", "fruitless", 1.0), ("CPT", "unauthorised", 0.0)]
    frame = pd.DataFrame(rows, columns=["demarcation_code", "item_code", "amount"])
    frame.insert(1, "financial_year_end_year", YEAR)
    return frame


def _aged_debtors() -> pd.DataFrame:
    def row(metro: str, amount_type: str, period: str, group: str, total: float) -> dict:
        # Half the debt is older than a year (g1), half is current (l30).
        return {
            "demarcation_code": metro,
            "financial_year_end_year": YEAR,
            "amount_type_code": amount_type,
            "period_length_length": period,
            "customer_group_code": group,
            "bad_amount": 0.0,
            "badi_amount": 0.0,
            "g1_amount": total / 2,
            "l1_amount": 0.0,
            "l120_amount": 0.0,
            "l150_amount": 0.0,
            "l180_amount": 0.0,
            "l30_amount": total / 2,
            "l60_amount": 0.0,
            "l90_amount": 0.0,
            "total_amount": total,
        }

    return pd.DataFrame(
        [
            row("CPT", "AUDA", "year", "", 200.0),
            row("CPT", "AUDA", "year", "2401", 150.0),  # customer-group breakdown, a repeat
            row("CPT", "ACT", "month", "", 999.0),  # ignored: an audited figure exists
            row("NMA", "ACT", "month", "", 50.0),  # the only figure, so it is used
        ]
    )


def _audit_opinions() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "demarcation_code": "CPT",
                "financial_year_end_year": YEAR,
                "opinion_code": "unqualified",
                "opinion_label": "Unqualified - No findings",
            }
        ]
    )


RAW_FRAMES = {
    "income_expenditure": _income_expenditure,
    "capital": _capital,
    "cash_flow": _cash_flow,
    "uifw_expenditure": _uifw,
    "aged_debtors": _aged_debtors,
    "audit_opinions": _audit_opinions,
}


@pytest.fixture
def raw_dir(tmp_path: Path) -> Path:
    directory = tmp_path / "raw"
    directory.mkdir()
    for name, make_frame in RAW_FRAMES.items():
        make_frame().to_parquet(directory / f"{name}.parquet", index=False)
    return directory


@pytest.fixture
def warehouse(tmp_path: Path, raw_dir: Path) -> Path:
    db_path = tmp_path / "test.duckdb"
    build_warehouse(db_path, raw_dir, [YEAR])
    return db_path


@pytest.fixture
def metro_year(warehouse: Path) -> pd.DataFrame:
    with duckdb.connect(str(warehouse), read_only=True) as con:
        return con.execute("select * from marts.metro_year").df().set_index("metro_code")
