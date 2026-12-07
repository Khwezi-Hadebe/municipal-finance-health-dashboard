"""Command line entry point: `uv run python -m munifin.cli <command>`."""

from __future__ import annotations

import argparse
import logging

from munifin.config import PROJECT_ROOT, Settings, load_settings
from munifin.ingest.client import MunicipalMoneyClient
from munifin.ingest.extract import extract_all
from munifin.metros import METRO_CODES
from munifin.report import write_snapshot
from munifin.repository import load_metro_year
from munifin.warehouse.build import build_warehouse


def ingest(settings: Settings) -> None:
    """Download every dataset for the eight metros into data/raw."""
    with MunicipalMoneyClient(settings.api_base_url, settings.http_timeout_seconds) as client:
        extract_all(client, list(METRO_CODES), settings.years, settings.raw_dir)


def build(settings: Settings) -> None:
    """Rebuild the DuckDB database (raw tables, staging views, marts) from data/raw."""
    build_warehouse(settings.db_path, settings.raw_dir, settings.years)


def report(settings: Settings) -> None:
    """Write reports/metrics_snapshot.md from the marts."""
    path = write_snapshot(
        load_metro_year(settings.db_path), PROJECT_ROOT / "reports" / "metrics_snapshot.md"
    )
    logging.getLogger(__name__).info("Wrote %s", path)


COMMANDS = {
    "ingest": ingest,
    "build": build,
    "report": report,
}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="munifin", description=__doc__)
    parser.add_argument("command", choices=sorted(COMMANDS))
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    COMMANDS[args.command](load_settings())


if __name__ == "__main__":
    main()
