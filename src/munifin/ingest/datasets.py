"""The six extracts this project needs, described as data rather than code.

Each `Dataset` says which cube to query, how to slice it and which fields to
keep. Cuts on metros and years are added at run time from the settings, so the
definitions below only hold what is specific to each dataset.

Amount types used:
    AUDA = audited actual, ADJB = adjusted budget, ORGB = original budget.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from munifin.ingest.client import CutValue

ANNUAL = {"period_length.length": ["year"]}
ACTUALS_AND_BUDGETS = {"amount_type.code": ["AUDA", "ADJB", "ORGB"]}


@dataclass(frozen=True)
class Dataset:
    name: str
    cube: str
    description: str
    drilldown: tuple[str, ...]
    extra_cuts: dict[str, list[CutValue]] = field(default_factory=dict)
    # Keep only year-end periods: the annual figure (period = the year) and month 12 (June).
    year_end_periods_only: bool = False


DATASETS: tuple[Dataset, ...] = (
    Dataset(
        name="income_expenditure",
        cube="incexp_v2",
        description="Statement of financial performance (mSCOA): revenue and spending by line item",
        drilldown=(
            "demarcation.code",
            "financial_year_end.year",
            "amount_type.code",
            "item.code",
            "item.label",
        ),
        extra_cuts={**ANNUAL, **ACTUALS_AND_BUDGETS},
    ),
    Dataset(
        name="capital",
        cube="capital_v2",
        description="Capital acquisition by type (new, renewal, upgrading, repairs)",
        drilldown=(
            "demarcation.code",
            "financial_year_end.year",
            "amount_type.code",
            "capital_type.code",
        ),
        extra_cuts={**ANNUAL, **ACTUALS_AND_BUDGETS},
    ),
    Dataset(
        name="cash_flow",
        cube="cflow_v2",
        description="Cash flow statement: cash actually received from ratepayers",
        drilldown=(
            "demarcation.code",
            "financial_year_end.year",
            "amount_type.code",
            "item.code",
            "item.label",
        ),
        extra_cuts={**ANNUAL, "amount_type.code": ["AUDA"]},
    ),
    Dataset(
        name="uifw_expenditure",
        cube="uifwexp",
        description="Unauthorised, irregular, fruitless and wasteful expenditure",
        drilldown=("demarcation.code", "financial_year_end.year", "item.code"),
    ),
    Dataset(
        name="aged_debtors",
        cube="aged_debtor_v2",
        description="Money owed to the metro at year end, by age of the debt",
        drilldown=(
            "demarcation.code",
            "financial_year_end.year",
            "amount_type.code",
            "period_length.length",
            "customer_group.code",
        ),
        # 2000 = total by income source. Several metros have no audited (AUDA) return for
        # some years, so we also take the June monthly return (ACT, period 12) as a fallback.
        extra_cuts={"amount_type.code": ["AUDA", "ACT"], "item.code": ["2000"]},
        year_end_periods_only=True,
    ),
    Dataset(
        name="audit_opinions",
        cube="audit_opinions",
        description="Auditor-General opinion on each year's financial statements",
        drilldown=(
            "demarcation.code",
            "financial_year_end.year",
            "opinion.code",
            "opinion.label",
        ),
    ),
)


def dataset_by_name(name: str) -> Dataset:
    for dataset in DATASETS:
        if dataset.name == name:
            return dataset
    raise KeyError(f"No dataset called {name!r}. Known: {[d.name for d in DATASETS]}")
