"""The eight metropolitan municipalities (category A) this project compares."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Metro:
    code: str
    name: str
    short_name: str  # for chart labels
    province: str


METROS: tuple[Metro, ...] = (
    Metro("BUF", "Buffalo City", "Buffalo City", "Eastern Cape"),
    Metro("CPT", "City of Cape Town", "Cape Town", "Western Cape"),
    Metro("EKU", "City of Ekurhuleni", "Ekurhuleni", "Gauteng"),
    Metro("ETH", "eThekwini", "eThekwini", "KwaZulu-Natal"),
    Metro("JHB", "City of Johannesburg", "Johannesburg", "Gauteng"),
    Metro("MAN", "Mangaung", "Mangaung", "Free State"),
    Metro("NMA", "Nelson Mandela Bay", "Nelson Mandela Bay", "Eastern Cape"),
    Metro("TSH", "City of Tshwane", "Tshwane", "Gauteng"),
)

METRO_CODES: tuple[str, ...] = tuple(metro.code for metro in METROS)
