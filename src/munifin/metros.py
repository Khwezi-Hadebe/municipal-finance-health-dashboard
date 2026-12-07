"""The eight metropolitan municipalities (category A) this project compares."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Metro:
    code: str
    name: str
    province: str


METROS: tuple[Metro, ...] = (
    Metro("BUF", "Buffalo City", "Eastern Cape"),
    Metro("CPT", "City of Cape Town", "Western Cape"),
    Metro("EKU", "City of Ekurhuleni", "Gauteng"),
    Metro("ETH", "eThekwini", "KwaZulu-Natal"),
    Metro("JHB", "City of Johannesburg", "Gauteng"),
    Metro("MAN", "Mangaung", "Free State"),
    Metro("NMA", "Nelson Mandela Bay", "Eastern Cape"),
    Metro("TSH", "City of Tshwane", "Gauteng"),
)

METRO_CODES: tuple[str, ...] = tuple(metro.code for metro in METROS)
