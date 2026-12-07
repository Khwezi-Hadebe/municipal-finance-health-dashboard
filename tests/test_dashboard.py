import tomllib
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from munifin.config import PROJECT_ROOT
from munifin.dashboard import charts, components, theme
from munifin.dashboard.data import default_year, metros_without_usable_value, value_for
from munifin.indicators import INDICATORS, Status, indicator
from munifin.warehouse.build import build_warehouse

APP_PATH = str(PROJECT_ROOT / "app" / "streamlit_app.py")
EM_DASH = chr(0x2014)


# Theme -------------------------------------------------------------------------------


def test_streamlit_config_matches_theme_tokens() -> None:
    config = tomllib.loads((PROJECT_ROOT / ".streamlit" / "config.toml").read_text())["theme"]

    assert config["primaryColor"] == theme.ACCENT
    assert config["backgroundColor"] == theme.BACKGROUND
    assert config["secondaryBackgroundColor"] == theme.ICE_200
    assert config["textColor"] == theme.TEXT_PRIMARY


def test_css_uses_the_tokens() -> None:
    css = theme.css()
    assert theme.OCEAN_900 in css
    assert theme.ACCENT in css
    assert "prefers-reduced-motion" in css


# Components ----------------------------------------------------------------------------


def test_kpi_card_escapes_and_shows_status() -> None:
    html = components.kpi_card(indicator("collection_rate"), 0.97, 0.93)

    assert "97.0%" in html
    assert "Within norm" in html
    assert "Up 4.0 percentage points on last year" in html


def test_kpi_card_hides_implausible_values() -> None:
    html = components.kpi_card(indicator("collection_rate"), -0.1, 0.9)

    assert "Check data" in html
    assert "-10.0%" not in html
    assert "No comparable figure" in html


def test_change_text_in_days() -> None:
    assert (
        components.change_text(indicator("debtor_days"), 300.0, 320.0)
        == "Down 20 days on last year"
    )


def test_panel_escapes_text() -> None:
    assert "&lt;script&gt;" in components.panel("Title", ["<script>"])


def test_ui_text_has_no_em_dashes() -> None:
    sources = [
        PROJECT_ROOT / "app" / "streamlit_app.py",
        *(PROJECT_ROOT / "src" / "munifin" / "dashboard").glob("*.py"),
        PROJECT_ROOT / "src" / "munifin" / "indicators.py",
    ]
    for path in sources:
        assert EM_DASH not in path.read_text(), path


# Data shaping ---------------------------------------------------------------------------


def _frame() -> pd.DataFrame:
    rows = []
    for year in (2023, 2024, 2025):
        for i, code in enumerate(["BUF", "CPT", "EKU", "ETH", "JHB"]):
            row = {"metro_code": code, "short_name": code.title(), "financial_year": year}
            for item in INDICATORS:
                norm = item.norm_high if item.norm_high is not None else item.norm_low
                row[item.column] = norm + i * 0.01
            if year == 2025:
                row["irregular_share_of_opex"] = None  # not published yet
            rows.append(row)
    return pd.DataFrame(rows)


def test_default_year_skips_years_with_missing_indicators() -> None:
    assert default_year(_frame()) == 2024


def test_value_for_returns_none_when_missing() -> None:
    frame = _frame()
    assert value_for(frame, "CPT", 2024, "collection_rate") == pytest.approx(0.96)
    assert value_for(frame, "CPT", 2025, "irregular_share_of_opex") is None
    assert value_for(frame, "TSH", 2024, "collection_rate") is None


def test_metros_without_usable_value() -> None:
    frame = _frame()
    frame.loc[0, "collection_rate"] = -1.0
    year_2023 = frame[frame.financial_year == 2023]
    assert metros_without_usable_value(year_2023, indicator("collection_rate")) == ["Buf"]


# Charts ---------------------------------------------------------------------------------


def test_comparison_bar_highlights_the_focus_metro() -> None:
    frame = _frame()
    year_2024 = frame[frame.financial_year == 2024]
    fig = charts.comparison_bar(year_2024, indicator("collection_rate"), "CPT")
    bar = fig.data[0]

    colours = dict(zip(bar.y, bar.marker.color, strict=True))
    assert colours["Cpt"] == theme.SERIES_FOCUS
    assert colours["Buf"] == theme.SERIES_OTHER
    assert list(bar.y)[0] == "Jhb"  # highest collection rate first


def test_trend_lines_draw_the_focus_metro_last() -> None:
    fig = charts.trend_lines(_frame(), indicator("debtor_days"), "EKU")
    assert fig.data[-1].name == "Eku"
    assert len(fig.data) == 5


# The whole app ---------------------------------------------------------------------------


def test_app_shows_setup_steps_when_no_data(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("MUNIFIN_DATA_DIR", str(tmp_path))

    app = AppTest.from_file(APP_PATH, default_timeout=60).run()

    assert not app.exception
    html = " ".join(block.value for block in app.markdown)
    assert "make ingest" in html


def test_app_renders_with_data(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, raw_dir: Path
) -> None:
    build_warehouse(tmp_path / "munifin.duckdb", raw_dir, [2024])
    monkeypatch.setenv("MUNIFIN_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("MUNIFIN_FIRST_YEAR", "2024")
    monkeypatch.setenv("MUNIFIN_LAST_YEAR", "2024")

    app = AppTest.from_file(APP_PATH, default_timeout=60).run()

    assert not app.exception
    html = " ".join(block.value for block in app.markdown)
    assert "Municipal Finance Health" in html
    assert "kpi-card" in html
    assert len(app.tabs) == 5

    app.selectbox[0].set_value("CPT").run()
    html = " ".join(block.value for block in app.markdown)
    assert Status.MEETS.value in html  # Cape Town's 97.5% collection rate meets the norm


def test_change_text_rounds_tiny_changes_to_unchanged() -> None:
    item = indicator("employee_cost_share")
    assert components.change_text(item, 0.2590, 0.2591) == "Unchanged on last year"
