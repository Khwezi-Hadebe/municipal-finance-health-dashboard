from pathlib import Path

import pytest

from munifin.config import DEFAULT_API_BASE_URL, load_settings
from munifin.metros import METRO_CODES


def test_defaults_cover_recent_audited_years(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("MUNIFIN_FIRST_YEAR", "MUNIFIN_LAST_YEAR", "MUNIFIN_API_BASE_URL"):
        monkeypatch.delenv(name, raising=False)

    settings = load_settings()

    assert settings.api_base_url == DEFAULT_API_BASE_URL
    assert settings.years == [2020, 2021, 2022, 2023, 2024, 2025]


def test_environment_overrides(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("MUNIFIN_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("MUNIFIN_FIRST_YEAR", "2022")
    monkeypatch.setenv("MUNIFIN_LAST_YEAR", "2023")
    monkeypatch.setenv("MUNIFIN_API_BASE_URL", "https://example.org/api/")

    settings = load_settings()

    assert settings.db_path == tmp_path / "munifin.duckdb"
    assert settings.raw_dir == tmp_path / "raw"
    assert settings.years == [2022, 2023]
    assert settings.api_base_url == "https://example.org/api"


def test_rejects_inverted_year_range(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MUNIFIN_FIRST_YEAR", "2025")
    monkeypatch.setenv("MUNIFIN_LAST_YEAR", "2020")

    with pytest.raises(ValueError, match="after"):
        load_settings()


def test_all_eight_metros_are_listed() -> None:
    assert len(METRO_CODES) == 8
    assert len(set(METRO_CODES)) == 8
