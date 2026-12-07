"""Municipal Finance Health Dashboard. Run with `make app`.

This file only lays out the page. Data access, indicator logic, charts and HTML
components live in the `munifin` package so they can be tested on their own.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from munifin.config import load_settings
from munifin.dashboard import charts, components, theme
from munifin.dashboard.data import (
    default_year,
    metros_without_usable_value,
    value_for,
    year_slice,
)
from munifin.indicators import INDICATORS, Status, Theme, add_statuses, indicator, plausible_only
from munifin.metros import METROS
from munifin.report import irregular_totals
from munifin.repository import WarehouseNotBuiltError, load_metro_year

SOURCE_NOTE = (
    "Source: National Treasury, Municipal Money API (municipaldata.treasury.gov.za). "
    "Financial years end on 30 June."
)


@st.cache_data(show_spinner="Loading the warehouse...")
def load_frame(db_path: str, modified: float) -> pd.DataFrame:
    """Cached read of the mart. `modified` busts the cache after `make build`."""
    return load_metro_year(Path(db_path))


def render_hero(years: list[int]) -> None:
    span = f"FY{years[0]} to FY{years[-1]}" if years else "No data yet"
    st.markdown(
        components.hero(
            eyebrow="South Africa's eight metros",
            title="Municipal Finance Health",
            body=(
                "How the metros spend, how much irregular expenditure they disclose and how "
                "well they collect what they bill, measured against National Treasury's "
                "MFMA Circular 71 norms."
            ),
            meta=f"{span}  ·  Audited figures  ·  Municipal Money API",
        ),
        unsafe_allow_html=True,
    )


def render_missing_warehouse(error: Exception) -> None:
    st.markdown(
        components.empty_state(
            "The data has not been downloaded yet",
            f"{error} These commands download about 100 KB from the Municipal Money API "
            "and build the local DuckDB file:",
            ["make setup", "make ingest", "make build", "make app"],
        ),
        unsafe_allow_html=True,
    )


def render_controls(frame: pd.DataFrame) -> tuple[str, int]:
    names = {metro.code: f"{metro.name} ({metro.code})" for metro in METROS}
    years = sorted(frame["financial_year"].unique().tolist())
    left, right, _ = st.columns([2, 1, 2])
    focus = left.selectbox(
        "Metro in focus",
        options=list(names),
        index=list(names).index("CPT"),
        format_func=names.get,
        help="Highlighted in every chart. The other metros stay visible for comparison.",
    )
    year = right.selectbox(
        "Financial year",
        options=years,
        index=years.index(default_year(frame)),
        format_func=lambda y: f"FY{y} (to June {y})",
        help="Defaults to the latest year with enough audited data for every indicator.",
    )
    return focus, int(year)


def render_kpis(frame: pd.DataFrame, focus: str, year: int) -> None:
    cards = [
        components.kpi_card(
            item,
            value_for(frame, focus, year, item.column),
            value_for(frame, focus, year - 1, item.column),
        )
        for item in INDICATORS
    ]
    st.markdown(components.kpi_grid(cards), unsafe_allow_html=True)


def render_indicator(
    frame: pd.DataFrame, clean: pd.DataFrame, column: str, focus: str, year: int
) -> None:
    """A bar chart for the chosen year next to a trend chart, with a note on gaps."""
    item = indicator(column)
    st.markdown(f"#### {item.label}")
    st.markdown(
        f'<p class="section-note">{item.explainer} Norm: {item.norm_text}.</p>',
        unsafe_allow_html=True,
    )
    left, right = st.columns([1, 1.25], gap="large")
    clean_year = year_slice(clean, year)
    with left:
        st.caption(f"FY{year}, best at the top")
        if clean_year[column].notna().any():
            st.plotly_chart(charts.comparison_bar(clean_year, item, focus), width="stretch")
        else:
            st.info(f"No metro has a usable {item.label.lower()} for FY{year}.")
    with right:
        st.caption("Every year")
        st.plotly_chart(charts.trend_lines(clean, item, focus), width="stretch")
    missing = metros_without_usable_value(year_slice(frame, year), item)
    if missing:
        st.caption(f"Not shown for FY{year} (missing or implausible): {', '.join(missing)}.")


def render_irregular_totals(frame: pd.DataFrame, focus: str) -> None:
    st.markdown("#### Irregular expenditure in rand, all years")
    st.markdown(
        '<p class="section-note">Sum of the years with a plausible figure. Implausible years '
        "(see Data quality) are left out.</p>",
        unsafe_allow_html=True,
    )
    totals = irregular_totals(frame).reset_index()
    totals = totals.merge(frame[["metro_code", "short_name"]].drop_duplicates(), on="metro_code")
    st.plotly_chart(charts.rand_bar(totals, focus), width="stretch")


def render_data_quality(frame: pd.DataFrame, year: int) -> None:
    st.markdown("#### What each metro reported")
    st.markdown(
        f'<p class="section-note">Status of every indicator in FY{year}. Implausible means the '
        "audited figure fails a sanity check, for example negative cash receipts or capital "
        "spending many times the budget.</p>",
        unsafe_allow_html=True,
    )
    statuses = add_statuses(year_slice(frame, year))
    matrix = statuses.set_index("short_name")[[f"{i.column}_status" for i in INDICATORS]]
    matrix.columns = [i.label for i in INDICATORS]
    st.dataframe(matrix.astype(str), width="stretch")

    st.markdown("#### Implausible values, every year")
    rows = [
        {
            "Metro": row["short_name"],
            "Year": f"FY{row['financial_year']}",
            "Indicator": item.label,
            "Reported value": item.format(row[item.column]),
        }
        for _, row in frame.iterrows()
        for item in INDICATORS
        if item.assess(row[item.column]) is Status.CHECK_DATA
    ]
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    else:
        st.success("No implausible values in the current data.")


def render_method() -> None:
    for group in Theme:
        paragraphs = [
            f"{item.label}: {item.explainer} Norm: {item.norm_text}."
            for item in INDICATORS
            if item.theme is group
        ]
        st.markdown(components.panel(group.value, paragraphs), unsafe_allow_html=True)
    st.markdown(
        components.panel(
            "Caveats",
            [
                "All figures are what the metros submitted to Treasury. Some audited returns "
                "are clearly wrong, so every indicator has a plausible range and values outside "
                "it are flagged rather than charted.",
                "Debtor days use gross debtors. Where a metro has no audited debtor return, the "
                "June in-year return is used instead.",
                "Irregular expenditure is spending that did not follow the law, mostly "
                "procurement rules. It is a governance signal, not a measure of theft.",
            ],
        ),
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="Municipal Finance Health", page_icon="📊", layout="wide")
    st.markdown(theme.css(), unsafe_allow_html=True)
    settings = load_settings()

    try:
        db_path = settings.db_path
        frame = load_frame(str(db_path), db_path.stat().st_mtime if db_path.exists() else 0.0)
    except WarehouseNotBuiltError as error:
        render_hero([])
        render_missing_warehouse(error)
        return

    render_hero(sorted(frame["financial_year"].unique().tolist()))
    focus, year = render_controls(frame)
    render_kpis(frame, focus, year)
    clean = plausible_only(frame)

    spending, irregular, revenue, quality, method = st.tabs(
        ["Spending", "Irregular expenditure", "Revenue collection", "Data quality", "Method"]
    )
    with spending:
        for column in ("capex_budget_execution", "opex_budget_execution", "employee_cost_share"):
            render_indicator(frame, clean, column, focus, year)
    with irregular:
        render_indicator(frame, clean, "irregular_share_of_opex", focus, year)
        render_irregular_totals(frame, focus)
    with revenue:
        for column in ("collection_rate", "debtor_days"):
            render_indicator(frame, clean, column, focus, year)
    with quality:
        render_data_quality(frame, year)
    with method:
        render_method()

    st.caption(SOURCE_NOTE)


main()
