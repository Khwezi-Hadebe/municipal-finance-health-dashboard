from datetime import date

import pandas as pd

from munifin.indicators import indicator
from munifin.report import (
    format_cell,
    irregular_totals,
    markdown_table,
    metro_medians,
    render_snapshot,
)


def _frame() -> pd.DataFrame:
    """Two metros, two years. NMA's 2024 collection rate is a reporting error."""
    return pd.DataFrame(
        {
            "metro_code": ["CPT", "CPT", "NMA", "NMA"],
            "financial_year": [2023, 2024, 2023, 2024],
            "opex_budget_execution": [0.96, 0.98, 1.0, 1.04],
            "capex_budget_execution": [0.8, 0.9, 0.7, None],
            "employee_cost_share": [0.3, 0.3, 0.25, 0.24],
            "irregular_share_of_opex": [0.01, 0.02, 0.7, 0.1],
            "irregular_expenditure": [1e9, 2e9, 9e9, 1e9],
            "collection_rate": [1.0, 0.98, 0.8, -0.1],
            "debtor_days": [90.0, 80.0, 400.0, 500.0],
        }
    )


def test_markdown_table() -> None:
    assert markdown_table(["a", "b"], [["1", "2"]]) == "| a | b |\n| --- | --- |\n| 1 | 2 |"


def test_format_cell_marks_implausible_and_missing_values() -> None:
    rate = indicator("collection_rate")
    assert format_cell(rate, 0.97) == "97.0%"
    assert format_cell(rate, -0.1) == "-10.0% (implausible)"
    assert format_cell(rate, None) == "n/a"


def test_medians_skip_implausible_values() -> None:
    medians = metro_medians(_frame())

    assert medians.loc["CPT", "collection_rate"] == 0.99
    assert medians.loc["NMA", "collection_rate"] == 0.8  # -10% left out


def test_irregular_totals_leave_out_implausible_years() -> None:
    totals = irregular_totals(_frame())

    assert totals.loc["CPT", "total"] == 3e9
    assert totals.loc["NMA", "total"] == 1e9  # the 70%-of-spending year is left out
    assert totals.loc["NMA", "years"] == 1


def test_render_snapshot_has_a_section_per_indicator() -> None:
    text = render_snapshot(_frame(), generated_on=date(2026, 1, 1))

    assert text.startswith("# Metrics snapshot")
    assert "Generated on 2026-01-01" in text
    assert "## Collection rate" in text
    assert "## Debtor days" in text
    assert "| NMA |" in text
