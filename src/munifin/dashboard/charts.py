"""Plotly figures for the dashboard.

One visual rule throughout: the metro in focus is drawn in the accent colour and every
other metro in one muted ocean tint, so the eye goes to the focus and the comparison
stays readable without an eight-colour legend. The norm is a soft aqua band or line.
Implausible values are dropped before plotting (see `munifin.indicators`).
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from munifin.dashboard import theme
from munifin.indicators import Indicator


def _axis_format(item: Indicator) -> dict:
    if item.unit == "days":
        return {"tickformat": ",.0f", "ticksuffix": " d"}
    return {"tickformat": ".0%"}


def _hover_value(item: Indicator) -> str:
    return "%{x:,.0f} days" if item.unit == "days" else "%{x:.1%}"


def _base_layout(fig: go.Figure, height: int) -> go.Figure:
    fig.update_layout(
        height=height,
        margin={"l": 10, "r": 20, "t": 10, "b": 10},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": theme.FONT_STACK, "color": theme.TEXT_PRIMARY, "size": 13},
        hoverlabel={
            "bgcolor": theme.OCEAN_900,
            "font": {"color": theme.ICE_50, "family": theme.FONT_STACK},
            "bordercolor": theme.OCEAN_900,
        },
        showlegend=False,
    )
    fig.update_xaxes(gridcolor=theme.GRID, zeroline=False, linecolor=theme.GRID)
    fig.update_yaxes(gridcolor=theme.GRID, zeroline=False, linecolor=theme.GRID)
    return fig


def _add_norm(fig: go.Figure, item: Indicator, horizontal: bool) -> None:
    """Shade the norm range (or draw the single norm line) on the value axis."""
    add_band = fig.add_vrect if horizontal else fig.add_hrect
    add_line = fig.add_vline if horizontal else fig.add_hline
    if item.norm_low is not None and item.norm_high is not None:
        add_band(item.norm_low, item.norm_high, fillcolor=theme.NORM_BAND, line_width=0)
    bound = item.norm_low if item.norm_high is None else item.norm_high
    if bound is not None and (item.norm_low is None or item.norm_high is None):
        add_line(bound, line_dash="dot", line_color=theme.NORM_LINE, line_width=1.5)


def comparison_bar(frame_year: pd.DataFrame, item: Indicator, focus_code: str) -> go.Figure:
    """Horizontal bars comparing every metro on one indicator in one year, best at the top."""
    data = frame_year.dropna(subset=[item.column]).copy()
    # Closest to the norm first; among metros inside the norm, the better value first.
    data["_distance"] = data[item.column].map(item.distance_from_norm)
    data = data.sort_values(["_distance", item.column], ascending=[True, not item.higher_is_better])
    is_focus = data["metro_code"] == focus_code
    edges = [theme.SERIES_FOCUS_EDGE if focus else theme.SERIES_OTHER for focus in is_focus]
    fig = go.Figure(
        go.Bar(
            x=data[item.column],
            y=data["short_name"],
            orientation="h",
            marker={
                "color": [theme.SERIES_FOCUS if f else theme.SERIES_OTHER for f in is_focus],
                "line": {"color": edges, "width": 1},
                "cornerradius": 6,
            },
            hovertemplate=f"%{{y}}<br>{_hover_value(item)}<extra></extra>",
        )
    )
    _add_norm(fig, item, horizontal=True)
    fig.update_xaxes(**_axis_format(item))
    fig.update_yaxes(autorange="reversed")  # first row of the sorted data at the top
    return _base_layout(fig, height=60 + 38 * max(len(data), 1))


def trend_lines(frame: pd.DataFrame, item: Indicator, focus_code: str) -> go.Figure:
    """One line per metro across the years; the focus metro is drawn last, on top."""
    fig = go.Figure()
    ordered = sorted(frame["metro_code"].unique(), key=lambda code: code == focus_code)
    for metro_code in ordered:
        series = frame[frame["metro_code"] == metro_code].sort_values("financial_year")
        focus = metro_code == focus_code
        fig.add_trace(
            go.Scatter(
                x=series["financial_year"],
                y=series[item.column],
                name=series["short_name"].iloc[0],
                mode="lines+markers",
                connectgaps=False,
                line={
                    "color": theme.SERIES_FOCUS if focus else theme.SERIES_OTHER,
                    "width": 4 if focus else 1.6,
                },
                marker={"size": 9 if focus else 5},
                opacity=1 if focus else 0.75,
                hovertemplate=(
                    "%{fullData.name}, FY%{x}<br>"
                    + ("%{y:,.0f} days" if item.unit == "days" else "%{y:.1%}")
                    + "<extra></extra>"
                ),
            )
        )
    _add_norm(fig, item, horizontal=False)
    fig.update_xaxes(dtick=1, tickprefix="FY")
    fig.update_yaxes(**_axis_format(item))
    return _base_layout(fig, height=360)


def rand_bar(totals: pd.DataFrame, focus_code: str) -> go.Figure:
    """Irregular expenditure in rand billions per metro.

    `totals` needs the columns metro_code, short_name and total (in rand).
    """
    data = totals.sort_values("total", ascending=True)
    is_focus = data["metro_code"] == focus_code
    fig = go.Figure(
        go.Bar(
            x=data["total"] / 1e9,
            y=data["short_name"],
            orientation="h",
            marker={
                "color": [theme.SERIES_FOCUS if f else theme.SERIES_OTHER for f in is_focus],
                "cornerradius": 6,
            },
            hovertemplate="%{y}<br>R%{x:,.2f} billion<extra></extra>",
        )
    )
    fig.update_xaxes(tickprefix="R", ticksuffix=" bn")
    return _base_layout(fig, height=60 + 38 * max(len(data), 1))
