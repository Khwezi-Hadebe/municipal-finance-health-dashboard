"""Shape the mart for the dashboard: pick years, slice and look up values."""

from __future__ import annotations

import pandas as pd

from munifin.indicators import INDICATORS, Indicator, plausible_only

# A year is a sensible default only if every indicator has usable values for at least
# half the metros. FY2025 fails this today because irregular expenditure is not out yet.
MIN_METROS_PER_INDICATOR = 4


def default_year(frame: pd.DataFrame) -> int:
    """The latest year with enough usable data across every indicator."""
    usable = plausible_only(frame).groupby("financial_year")[[i.column for i in INDICATORS]]
    counts = usable.count()
    complete = counts[(counts >= MIN_METROS_PER_INDICATOR).all(axis=1)]
    if complete.empty:
        return int(frame["financial_year"].max())
    return int(complete.index.max())


def year_slice(frame: pd.DataFrame, year: int) -> pd.DataFrame:
    return frame[frame["financial_year"] == year]


def value_for(frame: pd.DataFrame, metro_code: str, year: int, column: str) -> float | None:
    """One value, or None if the metro has no row or no figure for that year."""
    match = frame[(frame["metro_code"] == metro_code) & (frame["financial_year"] == year)]
    if match.empty or pd.isna(match.iloc[0][column]):
        return None
    return float(match.iloc[0][column])


def metros_without_usable_value(frame_year: pd.DataFrame, item: Indicator) -> list[str]:
    """Short names of metros whose value is missing or implausible in this slice."""
    mask = ~frame_year[item.column].map(item.is_plausible)
    return sorted(frame_year.loc[mask, "short_name"].tolist())
