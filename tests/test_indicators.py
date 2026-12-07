import math

import pandas as pd
import pytest

from munifin.indicators import INDICATORS, Status, add_statuses, indicator, plausible_only


@pytest.mark.parametrize(
    ("column", "value", "expected"),
    [
        ("collection_rate", 0.97, Status.MEETS),
        ("collection_rate", 1.05, Status.MEETS),  # arrears and VAT can push it over 100%
        ("collection_rate", 0.80, Status.OUTSIDE),
        ("collection_rate", 0.002, Status.CHECK_DATA),  # receipts not reported properly
        ("collection_rate", -0.1, Status.CHECK_DATA),
        ("collection_rate", None, Status.NOT_REPORTED),
        ("collection_rate", math.nan, Status.NOT_REPORTED),
        ("capex_budget_execution", 0.97, Status.MEETS),
        ("capex_budget_execution", 0.60, Status.OUTSIDE),
        ("capex_budget_execution", 19.4, Status.CHECK_DATA),
        ("opex_budget_execution", 1.12, Status.OUTSIDE),  # overspent
        ("irregular_share_of_opex", 0.0, Status.MEETS),
        ("irregular_share_of_opex", 0.02, Status.OUTSIDE),
        ("debtor_days", 25, Status.MEETS),
        ("debtor_days", 300, Status.OUTSIDE),
        ("employee_cost_share", 0.30, Status.MEETS),
        ("employee_cost_share", 0.20, Status.OUTSIDE),
    ],
)
def test_assess(column: str, value: float | None, expected: Status) -> None:
    assert indicator(column).assess(value) is expected


def test_format() -> None:
    assert indicator("collection_rate").format(0.9512) == "95.1%"
    assert indicator("debtor_days").format(365.4) == "365 days"
    assert indicator("debtor_days").format(None) == "n/a"


def test_every_norm_lies_inside_its_plausible_range() -> None:
    for item in INDICATORS:
        for bound in (item.norm_low, item.norm_high):
            if bound is not None:
                assert item.plausible_low <= bound <= item.plausible_high, item.column


def test_unknown_indicator_raises() -> None:
    with pytest.raises(KeyError):
        indicator("happiness_index")


def _frame(collection_rates: list[float | None]) -> pd.DataFrame:
    frame = pd.DataFrame({"collection_rate": collection_rates})
    for item in INDICATORS:
        if item.column not in frame:
            frame[item.column] = None
    return frame


def test_add_statuses_adds_one_column_per_indicator() -> None:
    result = add_statuses(_frame([0.97, 0.002]))

    assert result["collection_rate_status"].tolist() == [Status.MEETS, Status.CHECK_DATA]
    assert all(f"{item.column}_status" in result for item in INDICATORS)


def test_plausible_only_blanks_reporting_errors_and_keeps_the_rest() -> None:
    source = _frame([0.97, 0.002, None])

    result = plausible_only(source)

    assert result["collection_rate"].iloc[0] == 0.97
    assert pd.isna(result["collection_rate"].iloc[1])
    assert pd.isna(result["collection_rate"].iloc[2])
    assert source["collection_rate"].iloc[1] == 0.002  # the input is not changed


def test_distance_from_norm() -> None:
    opex = indicator("opex_budget_execution")
    assert opex.distance_from_norm(0.97) == 0
    assert opex.distance_from_norm(0.92) == pytest.approx(0.03)
    assert opex.distance_from_norm(1.06) == pytest.approx(0.06)
    assert indicator("collection_rate").distance_from_norm(1.1) == 0
