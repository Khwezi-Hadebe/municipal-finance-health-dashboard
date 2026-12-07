import httpx
import pytest

from munifin.ingest import client as client_module
from munifin.ingest.client import (
    MunicipalMoneyClient,
    MunicipalMoneyError,
    format_cut,
    format_order,
)


def test_format_cut_quotes_strings_but_not_numbers() -> None:
    cut = format_cut({"demarcation.code": ["CPT", "JHB"], "financial_year_end.year": [2024, 2025]})

    assert cut == 'demarcation.code:"CPT";"JHB"|financial_year_end.year:2024;2025'


def test_format_cut_rejects_an_empty_value_list() -> None:
    with pytest.raises(ValueError, match="no values"):
        format_cut({"item.code": []})


def test_format_order_sorts_by_every_field() -> None:
    assert format_order(["a.code", "b.year"]) == "a.code:asc,b.year:asc"


def _page(cells: list[dict], total: int) -> dict:
    return {"status": "ok", "cells": cells, "total_cell_count": total}


def test_aggregate_follows_pages_until_every_cell_is_fetched() -> None:
    pages = {
        "1": _page([{"x": 1}, {"x": 2}], total=3),
        "2": _page([{"x": 3}], total=3),
    }
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=pages[request.url.params["page"]])

    with MunicipalMoneyClient("https://api.test", transport=httpx.MockTransport(handler)) as api:
        cells = api.aggregate("uifwexp", ["x"], {"demarcation.code": ["CPT"]}, page_size=2)

    assert cells == [{"x": 1}, {"x": 2}, {"x": 3}]
    assert seen[0].url.path == "/cubes/uifwexp/aggregate"
    assert seen[0].url.params["cut"] == 'demarcation.code:"CPT"'
    assert seen[0].url.params["pagesize"] == "2"


def test_aggregate_retries_server_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(client_module.time, "sleep", lambda _: None)
    responses = iter([httpx.Response(502), httpx.Response(200, json=_page([{"x": 1}], 1))])

    def handler(request: httpx.Request) -> httpx.Response:
        return next(responses)

    with MunicipalMoneyClient("https://api.test", transport=httpx.MockTransport(handler)) as api:
        assert api.aggregate("cube", ["x"], {"x": ["a"]}) == [{"x": 1}]


def test_aggregate_gives_up_after_repeated_timeouts(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(client_module.time, "sleep", lambda _: None)
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        raise httpx.ReadTimeout("slow", request=request)

    with (
        MunicipalMoneyClient("https://api.test", transport=httpx.MockTransport(handler)) as api,
        pytest.raises(MunicipalMoneyError, match="Gave up"),
    ):
        api.aggregate("cube", ["x"], {"x": ["a"]})
    assert calls == client_module.MAX_ATTEMPTS


def test_client_errors_are_not_retried() -> None:
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(400, text="bad cut")

    with (
        MunicipalMoneyClient("https://api.test", transport=httpx.MockTransport(handler)) as api,
        pytest.raises(httpx.HTTPStatusError),
    ):
        api.aggregate("cube", ["x"], {"x": ["a"]})
    assert calls == 1


def test_error_payload_raises() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"status": "error", "message": "no such cube"})

    with (
        MunicipalMoneyClient("https://api.test", transport=httpx.MockTransport(handler)) as api,
        pytest.raises(MunicipalMoneyError, match="Unexpected response"),
    ):
        api.aggregate("nope", ["x"], {"x": ["a"]})
