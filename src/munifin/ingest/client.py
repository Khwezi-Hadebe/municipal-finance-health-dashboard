"""A small httpx client for the Municipal Money "cubes" API.

The API follows the Babbage/OpenSpending conventions:

    GET /cubes/{cube}/aggregate?drilldown=a|b&cut=a:"x";"y"|b:2024&order=a:asc&page=1&pagesize=N

Each response holds one page of `cells` (one per combination of drilldown
values) and a `total_cell_count`, so we keep asking for pages until we have
them all.
"""

from __future__ import annotations

import time
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import httpx

CutValue = str | int
Cell = dict[str, Any]

PAGE_SIZE = 10_000
MAX_ATTEMPTS = 3
RETRY_BACKOFF_SECONDS = 2.0


class MunicipalMoneyError(RuntimeError):
    """The API answered, but not with the data we asked for."""


def format_cut(cuts: Mapping[str, Iterable[CutValue]]) -> str:
    """Turn {"demarcation.code": ["CPT", "JHB"], "year": [2024]} into the API's cut syntax.

    Strings are quoted and numbers are not, matching what the API expects:
    `demarcation.code:"CPT";"JHB"|year:2024`.
    """
    parts = []
    for field, values in cuts.items():
        rendered = [f'"{value}"' if isinstance(value, str) else str(value) for value in values]
        if not rendered:
            raise ValueError(f"cut on {field!r} has no values")
        parts.append(f"{field}:{';'.join(rendered)}")
    return "|".join(parts)


def format_order(fields: Sequence[str]) -> str:
    """Order by every drilldown field so that paging is stable."""
    return ",".join(f"{field}:asc" for field in fields)


class MunicipalMoneyClient:
    """Fetches aggregated cells from one Municipal Money cube at a time."""

    def __init__(
        self,
        base_url: str,
        timeout_seconds: float = 90.0,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._http = httpx.Client(
            base_url=base_url,
            timeout=timeout_seconds,
            transport=transport,
            headers={"User-Agent": "municipal-finance-health-dashboard/1.0"},
        )

    def __enter__(self) -> MunicipalMoneyClient:
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()

    def close(self) -> None:
        self._http.close()

    def aggregate(
        self,
        cube: str,
        drilldown: Sequence[str],
        cuts: Mapping[str, Iterable[CutValue]],
        page_size: int = PAGE_SIZE,
    ) -> list[Cell]:
        """Return every aggregated cell for `cube`, following pagination."""
        params = {
            "drilldown": "|".join(drilldown),
            "cut": format_cut(cuts),
            "order": format_order(drilldown),
            "pagesize": str(page_size),
        }
        cells: list[Cell] = []
        page = 1
        while True:
            body = self._get_json(f"/cubes/{cube}/aggregate", {**params, "page": str(page)})
            if body.get("status") != "ok" or "cells" not in body:
                raise MunicipalMoneyError(f"Unexpected response from {cube}: {str(body)[:200]}")
            cells.extend(body["cells"])
            if not body["cells"] or len(cells) >= body["total_cell_count"]:
                return cells
            page += 1

    def _get_json(self, path: str, params: Mapping[str, str]) -> dict[str, Any]:
        """GET with a few retries for timeouts and server errors (the API is slow at times)."""
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                response = self._http.get(path, params=params)
                if response.status_code < 500:
                    response.raise_for_status()
                    return response.json()
                error: Exception = MunicipalMoneyError(f"HTTP {response.status_code} for {path}")
            except httpx.TransportError as exc:
                error = exc
            if attempt == MAX_ATTEMPTS:
                raise MunicipalMoneyError(f"Gave up on {path} after {attempt} attempts") from error
            time.sleep(RETRY_BACKOFF_SECONDS * attempt)
        raise AssertionError("unreachable")
