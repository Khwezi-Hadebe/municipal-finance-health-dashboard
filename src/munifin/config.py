"""Runtime settings, read from environment variables (or a local .env file).

The Municipal Money API is public and needs no credentials, so everything here
has a sensible default. Override values in `.env` (see `.env.example`).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DEFAULT_API_BASE_URL = "https://municipaldata.treasury.gov.za/api"


@dataclass(frozen=True)
class Settings:
    """Where to fetch data from, where to keep it and which years to cover."""

    api_base_url: str
    data_dir: Path
    first_year: int
    last_year: int
    http_timeout_seconds: float

    @property
    def raw_dir(self) -> Path:
        """Folder for raw API extracts (one Parquet file per dataset)."""
        return self.data_dir / "raw"

    @property
    def db_path(self) -> Path:
        """The DuckDB database file holding the raw and mart tables."""
        return self.data_dir / "munifin.duckdb"

    @property
    def years(self) -> list[int]:
        """Financial years to cover, labelled by the year they end (June)."""
        return list(range(self.first_year, self.last_year + 1))


def load_settings() -> Settings:
    """Build settings from the environment, falling back to defaults."""
    load_dotenv(PROJECT_ROOT / ".env")
    data_dir = Path(os.getenv("MUNIFIN_DATA_DIR", str(PROJECT_ROOT / "data")))
    settings = Settings(
        api_base_url=os.getenv("MUNIFIN_API_BASE_URL", DEFAULT_API_BASE_URL).rstrip("/"),
        data_dir=data_dir,
        first_year=int(os.getenv("MUNIFIN_FIRST_YEAR", "2020")),
        last_year=int(os.getenv("MUNIFIN_LAST_YEAR", "2025")),
        http_timeout_seconds=float(os.getenv("MUNIFIN_HTTP_TIMEOUT", "90")),
    )
    if settings.first_year > settings.last_year:
        raise ValueError(
            f"MUNIFIN_FIRST_YEAR ({settings.first_year}) is after "
            f"MUNIFIN_LAST_YEAR ({settings.last_year})"
        )
    return settings
