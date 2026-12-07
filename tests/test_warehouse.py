from pathlib import Path

import pandas as pd
import pytest

from munifin.metros import METRO_CODES
from munifin.repository import WarehouseNotBuiltError, load_metro_year
from munifin.warehouse.build import build_warehouse


def test_every_metro_gets_a_row_even_without_data(metro_year: pd.DataFrame) -> None:
    assert sorted(metro_year.index) == sorted(METRO_CODES)
    assert pd.isna(metro_year.loc["JHB", "opex_actual"])


def test_totals_ignore_subtotal_lines(metro_year: pd.DataFrame) -> None:
    cpt = metro_year.loc["CPT"]
    assert cpt["opex_actual"] == 400
    assert cpt["revenue_actual"] == 450
    assert cpt["billed_revenue"] == 400


def test_spending_mix_shares(metro_year: pd.DataFrame) -> None:
    cpt = metro_year.loc["CPT"]
    assert cpt["employee_cost_share"] == pytest.approx(0.30)
    assert cpt["contracted_services_share"] == pytest.approx(0.10)
    assert cpt["bulk_electricity_share"] == pytest.approx(0.25)


def test_operating_budget_prefers_adjusted_then_original(metro_year: pd.DataFrame) -> None:
    assert metro_year.loc["CPT", "opex_budget_type"] == "adjusted"
    assert metro_year.loc["CPT", "opex_budget_execution"] == pytest.approx(400 / 500)
    assert metro_year.loc["NMA", "opex_budget_type"] == "original"
    assert metro_year.loc["NMA", "opex_budget_execution"] == pytest.approx(100 / 200)


def test_capex_counts_new_renewal_and_upgrading_only(metro_year: pd.DataFrame) -> None:
    assert metro_year.loc["CPT", "capex_actual"] == 80
    assert metro_year.loc["CPT", "capex_budget_execution"] == pytest.approx(0.8)


def test_collection_rate_uses_rates_and_service_charge_receipts(metro_year: pd.DataFrame) -> None:
    assert metro_year.loc["CPT", "cash_from_ratepayers"] == 390
    assert metro_year.loc["CPT", "collection_rate"] == pytest.approx(390 / 400)


def test_irregular_share(metro_year: pd.DataFrame) -> None:
    assert metro_year.loc["CPT", "irregular_expenditure"] == 40
    assert metro_year.loc["CPT", "irregular_share_of_opex"] == pytest.approx(0.1)


def test_debtors_use_overall_total_and_prefer_audited(metro_year: pd.DataFrame) -> None:
    cpt = metro_year.loc["CPT"]
    assert cpt["debtors_total"] == 200
    assert cpt["debtors_source"] == "audited"
    assert cpt["debtor_days"] == pytest.approx(200 / 400 * 365)
    assert cpt["debt_over_90_days_share"] == pytest.approx(0.5)


def test_debtors_fall_back_to_june_return(metro_year: pd.DataFrame) -> None:
    assert metro_year.loc["NMA", "debtors_total"] == 50
    assert metro_year.loc["NMA", "debtors_source"] == "june_return"


def test_audit_opinion_is_joined(metro_year: pd.DataFrame) -> None:
    assert metro_year.loc["CPT", "audit_opinion_code"] == "unqualified"


def test_repository_reads_the_mart(warehouse: Path) -> None:
    frame = load_metro_year(warehouse)
    assert len(frame) == len(METRO_CODES)


def test_repository_explains_a_missing_database(tmp_path: Path) -> None:
    with pytest.raises(WarehouseNotBuiltError, match="make ingest build"):
        load_metro_year(tmp_path / "missing.duckdb")


def test_build_explains_missing_raw_files(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError, match="make ingest"):
        build_warehouse(tmp_path / "db.duckdb", tmp_path, [2024])
