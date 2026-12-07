# Municipal Finance Health Dashboard

I'm building a small, reproducible pipeline and dashboard that compares South Africa's eight metropolitan municipalities on three questions:

1. How do they spend, and do they spend what they budget?
2. How much irregular expenditure do they report?
3. How well do they collect the revenue they bill?

All data comes from National Treasury's [Municipal Money API](https://municipaldata.treasury.gov.za/), which is public and needs no account.

> Status: ingestion works. The DuckDB models, the dashboard and the findings brief arrive in later commits.

## Why this matters

Metros deliver water, electricity, refuse removal and roads to roughly 40% of South Africans, and they spend more than R300 billion a year between them. The Auditor-General reports irregular expenditure in the billions every year, and several metros carry debtor books that keep growing because billed revenue is not collected. Treasury publishes the numbers, but they sit in OLAP-style "cubes" that are hard to compare side by side. This project turns them into a handful of honest, comparable indicators.

## Data

`make ingest` calls the API's `/cubes/{cube}/aggregate` endpoint once per dataset (with paging) for the eight metros and the financial years 2020 to 2025 (each year ends on 30 June), and writes one Parquet file per dataset to `data/raw/`. The data folder is git-ignored.

| Dataset | Cube | What I use it for |
| --- | --- | --- |
| `income_expenditure` | `incexp_v2` | Billed revenue and operating spending, actual and budget |
| `capital` | `capital_v2` | Capital spending against the capital budget |
| `cash_flow` | `cflow_v2` | Cash actually received from ratepayers |
| `uifw_expenditure` | `uifwexp` | Irregular, fruitless and wasteful, and unauthorised expenditure |
| `aged_debtors` | `aged_debtor_v2` | Debtors at year end and how old the debt is |
| `audit_opinions` | `audit_opinions` | The Auditor-General's opinion for context |

Two things I learned while exploring the API:

- The aged-debtor totals repeat once per customer group, so summing them naively doubles the debtor book. I keep the customer-group dimension in the extract and filter to the overall total later.
- Several metros have no audited debtor return for some years. For those I also pull the June (month 12) in-year return, and the model will say which source each number came from.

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
make ingest  # downloads the six extracts into data/raw (about a minute)
make test    # runs the unit tests (offline, the API is mocked)
make lint    # ruff lint and format checks
```

## Next steps

- Build the metric tables in DuckDB
- Build the dashboard and write the findings brief
