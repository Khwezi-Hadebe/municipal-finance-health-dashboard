# Municipal Finance Health Dashboard

I'm building a small, reproducible pipeline and dashboard that compares South Africa's eight metropolitan municipalities on three questions:

1. How do they spend, and do they spend what they budget?
2. How much irregular expenditure do they report?
3. How well do they collect the revenue they bill?

All data comes from National Treasury's [Municipal Money API](https://municipaldata.treasury.gov.za/), which is public and needs no account.

> Status: project skeleton. Ingestion, the DuckDB models, the dashboard and the findings brief arrive in later commits.

## Why this matters

Metros deliver water, electricity, refuse removal and roads to roughly 40% of South Africans, and they spend more than R300 billion a year between them. The Auditor-General reports irregular expenditure in the billions every year, and several metros carry debtor books that keep growing because billed revenue is not collected. Treasury publishes the numbers, but they sit in OLAP-style "cubes" that are hard to compare side by side. This project turns them into a handful of honest, comparable indicators.

## Planned architecture

```mermaid
flowchart LR
    API[Municipal Money API] -->|httpx| RAW[data/raw/*.parquet]
    RAW --> DUCK[(DuckDB)]
    DUCK --> MARTS[metric tables]
    MARTS --> APP[Streamlit dashboard]
    MARTS --> BRIEF[Findings brief]
```

## Tech stack

- Python 3.12, managed with uv
- httpx and pandas for extraction
- DuckDB for storage and SQL transforms
- Streamlit and Plotly for the dashboard
- pytest and ruff for tests and linting

## Run it locally

```bash
make setup   # creates .venv with pinned dependencies (needs uv)
make test    # runs the unit tests
make lint    # ruff lint and format checks
```

## Next steps

- Ingest the cubes for the eight metros
- Build the metric tables in DuckDB
- Build the dashboard and write the findings brief
