"""Generate `reports/metrics_snapshot.md`: the numbers behind the findings brief.

The snapshot is regenerated from the warehouse, so the brief can always be checked
against it. It shows every indicator for every metro and year, marks values that fail
the plausibility check, and summarises each metro with the median of its usable years.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date
from pathlib import Path

import pandas as pd

from munifin.indicators import INDICATORS, Indicator, Status, indicator, plausible_only


def markdown_table(headers: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    """Render a simple GitHub-flavoured Markdown table."""
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return "\n".join(lines)


def format_cell(item: Indicator, value: float | None) -> str:
    """Format one value, marking implausible ones so they are not read as real."""
    status = item.assess(value)
    if status is Status.NOT_REPORTED:
        return "n/a"
    text = item.format(value)
    return f"{text} (implausible)" if status is Status.CHECK_DATA else text


def indicator_by_year(frame: pd.DataFrame, item: Indicator) -> str:
    """Metro-by-year table of one indicator."""
    years = sorted(frame["financial_year"].unique())
    rows = []
    for metro_code, group in frame.groupby("metro_code", sort=True):
        values = group.set_index("financial_year")[item.column]
        rows.append([metro_code, *(format_cell(item, values.get(year)) for year in years)])
    return markdown_table(["Metro", *(f"FY{year}" for year in years)], rows)


def metro_medians(frame: pd.DataFrame) -> pd.DataFrame:
    """Median of each indicator per metro, using plausible values only."""
    columns = [item.column for item in INDICATORS]
    clean = plausible_only(frame)
    return clean.groupby("metro_code")[columns].median()


def summary_table(frame: pd.DataFrame) -> str:
    medians = metro_medians(frame)
    usable = plausible_only(frame).groupby("metro_code")[[i.column for i in INDICATORS]].count()
    rows = []
    for metro_code in medians.index:
        cells = [
            f"{item.format(medians.loc[metro_code, item.column])} "
            f"({usable.loc[metro_code, item.column]} yrs)"
            for item in INDICATORS
        ]
        rows.append([metro_code, *cells])
    return markdown_table(["Metro", *(item.label for item in INDICATORS)], rows)


def irregular_totals(frame: pd.DataFrame) -> pd.DataFrame:
    """Rand total of irregular expenditure per metro, leaving out implausible years.

    A year is left out only when its share of spending fails the plausibility check, not
    when the share is unknown because spending was not reported.
    """
    share = indicator("irregular_share_of_opex")
    usable = frame["irregular_share_of_opex"].map(share.assess) != Status.CHECK_DATA
    return (
        frame[usable]
        .groupby("metro_code")["irregular_expenditure"]
        .agg(total="sum", years="count")
        .sort_values("total", ascending=False)
    )


def irregular_totals_table(frame: pd.DataFrame) -> str:
    rows = [
        [metro_code, f"R{row['total'] / 1e9:,.2f} bn", str(int(row["years"]))]
        for metro_code, row in irregular_totals(frame).iterrows()
    ]
    return markdown_table(["Metro", "Irregular expenditure, usable years", "Years"], rows)


def render_snapshot(frame: pd.DataFrame, generated_on: date | None = None) -> str:
    generated_on = generated_on or date.today()
    years = sorted(frame["financial_year"].unique())
    parts = [
        "# Metrics snapshot",
        "",
        f"Generated on {generated_on.isoformat()} by `make report` from the Municipal Money API "
        f"(financial years {years[0]} to {years[-1]}, each ending 30 June). Do not edit by hand.",
        "",
        "Values marked (implausible) fail a sanity check (see `src/munifin/indicators.py`) and "
        "are left out of the medians, charts and rankings. n/a means the metro did not report it.",
        "",
        "## Summary: median of usable years",
        "",
        summary_table(frame),
        "",
        "## Irregular expenditure in rand",
        "",
        irregular_totals_table(frame),
        "",
    ]
    for item in INDICATORS:
        parts += [
            f"## {item.label}",
            "",
            f"{item.explainer} Norm: {item.norm_text}.",
            "",
            indicator_by_year(frame, item),
            "",
        ]
    return "\n".join(parts)


def write_snapshot(frame: pd.DataFrame, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_snapshot(frame))
    return path
