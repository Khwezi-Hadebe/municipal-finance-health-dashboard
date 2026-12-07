"""The indicators, their norms and how a single value is judged.

Norms come from National Treasury's MFMA Circular 71 (financial ratios and norms for
municipalities). Each indicator also has a plausible range: values outside it are almost
certainly reporting errors (for example audited capital spending at 19 times the budget,
or negative cash receipts), so they are flagged instead of being charted or ranked.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

import pandas as pd


class Theme(StrEnum):
    SPENDING = "Spending"
    IRREGULAR = "Irregular expenditure"
    REVENUE = "Revenue collection"


class Status(StrEnum):
    MEETS = "Within norm"
    OUTSIDE = "Outside norm"
    NOT_REPORTED = "Not reported"
    CHECK_DATA = "Implausible value"


@dataclass(frozen=True)
class Indicator:
    column: str
    label: str
    theme: Theme
    unit: Literal["percent", "days"]
    norm_text: str
    norm_low: float | None
    norm_high: float | None
    plausible_low: float
    plausible_high: float
    higher_is_better: bool
    explainer: str

    def is_plausible(self, value: float | None) -> bool:
        return _has_value(value) and self.plausible_low <= value <= self.plausible_high

    def assess(self, value: float | None) -> Status:
        if not _has_value(value):
            return Status.NOT_REPORTED
        if not self.is_plausible(value):
            return Status.CHECK_DATA
        below = self.norm_low is not None and value < self.norm_low
        above = self.norm_high is not None and value > self.norm_high
        return Status.OUTSIDE if below or above else Status.MEETS

    def distance_from_norm(self, value: float) -> float:
        """How far a value sits outside the norm (0 when inside). Used to rank metros."""
        if self.norm_low is not None and value < self.norm_low:
            return self.norm_low - value
        if self.norm_high is not None and value > self.norm_high:
            return value - self.norm_high
        return 0.0

    def format(self, value: float | None) -> str:
        if not _has_value(value):
            return "n/a"
        if self.unit == "days":
            return f"{value:,.0f} days"
        return f"{value:.1%}"


def _has_value(value: float | None) -> bool:
    return value is not None and not (isinstance(value, float) and math.isnan(value))


INDICATORS: tuple[Indicator, ...] = (
    Indicator(
        column="opex_budget_execution",
        label="Operating budget spent",
        theme=Theme.SPENDING,
        unit="percent",
        norm_text="95% to 100% of the budget",
        norm_low=0.95,
        norm_high=1.00,
        plausible_low=0.5,
        plausible_high=1.5,
        higher_is_better=False,
        explainer="Audited operating spending as a share of the adjusted (or original) budget. "
        "Above 100% means the metro spent more than council approved.",
    ),
    Indicator(
        column="capex_budget_execution",
        label="Capital budget spent",
        theme=Theme.SPENDING,
        unit="percent",
        norm_text="95% to 100% of the budget",
        norm_low=0.95,
        norm_high=1.00,
        plausible_low=0.05,
        plausible_high=1.5,
        higher_is_better=True,
        explainer="Audited spending on new, renewed and upgraded assets as a share of the "
        "capital budget. Underspending usually means delayed infrastructure.",
    ),
    Indicator(
        column="employee_cost_share",
        label="Employee costs share of spending",
        theme=Theme.SPENDING,
        unit="percent",
        norm_text="25% to 40% of operating spending",
        norm_low=0.25,
        norm_high=0.40,
        plausible_low=0.05,
        plausible_high=0.8,
        higher_is_better=False,
        explainer="Salaries and benefits of staff as a share of audited operating spending.",
    ),
    Indicator(
        column="irregular_share_of_opex",
        label="Irregular expenditure share of spending",
        theme=Theme.IRREGULAR,
        unit="percent",
        norm_text="0%",
        norm_low=None,
        norm_high=0.0,
        plausible_low=0.0,
        # Above half of all spending in one year, the figure is almost certainly a cumulative
        # balance carried over from earlier years, not irregular spending incurred that year.
        plausible_high=0.5,
        higher_is_better=False,
        explainer="Irregular expenditure disclosed for the year (spending that broke supply-chain "
        "or other legal rules) as a share of operating spending. It is not the same as theft: "
        "much of it is procurement that did not follow the rules.",
    ),
    Indicator(
        column="collection_rate",
        label="Collection rate",
        theme=Theme.REVENUE,
        unit="percent",
        norm_text="95% or more",
        norm_low=0.95,
        norm_high=None,
        plausible_low=0.4,
        plausible_high=1.2,
        higher_is_better=True,
        explainer="Cash received for property rates and service charges as a share of what was "
        "billed for them. Receipts include VAT and arrears, so well-run metros can top 100%.",
    ),
    Indicator(
        column="debtor_days",
        label="Debtor days",
        theme=Theme.REVENUE,
        unit="days",
        norm_text="30 days (net debtors)",
        norm_low=None,
        norm_high=30.0,
        plausible_low=0.0,
        plausible_high=2000.0,
        higher_is_better=False,
        explainer="Gross money owed at year end divided by a day's billed rates and service "
        "charges. Circular 71 uses net debtors, so this is stricter than the norm.",
    ),
)


def indicator(column: str) -> Indicator:
    for item in INDICATORS:
        if item.column == column:
            return item
    raise KeyError(column)


def add_statuses(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with a `<column>_status` column for every indicator."""
    result = frame.copy()
    for item in INDICATORS:
        result[f"{item.column}_status"] = result[item.column].map(item.assess)
    return result


def plausible_only(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy where implausible indicator values are set to NaN.

    Use this before charting, ranking or averaging so a single reporting error does not
    dominate the picture. The original values stay visible in the data-quality table.
    """
    result = frame.copy()
    for item in INDICATORS:
        mask = result[item.column].map(item.is_plausible)
        result[item.column] = result[item.column].where(mask)
    return result
