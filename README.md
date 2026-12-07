# Municipal Finance Health Dashboard

I'm building a small, reproducible pipeline and dashboard that compares South Africa's eight metropolitan municipalities on three questions:

1. How do they spend, and do they spend what they budget?
2. How much irregular expenditure do they report?
3. How well do they collect the revenue they bill?

All data comes from National Treasury's [Municipal Money API](https://municipaldata.treasury.gov.za/), which is public and needs no account.

> Status: ingestion, the DuckDB models and the metrics snapshot work. The dashboard and the findings brief arrive in later commits.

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

## Data model

`make build` loads the Parquet files into DuckDB (`data/munifin.duckdb`) and runs two SQL files:

- `src/munifin/warehouse/sql/01_staging.sql`: one view per extract. It renames columns, groups mSCOA line items (rates, service charges, other revenue, operating spending), keeps only capital spending on new, renewed and upgraded assets, and removes the debtor double counting.
- `src/munifin/warehouse/sql/02_marts.sql`: `marts.metro_year`, one row per metro and financial year with every indicator. Every metro gets a row for every year, so a gap shows up as a gap instead of disappearing.

## Indicators and norms

Each indicator is compared with the norm in National Treasury's MFMA Circular 71 (`src/munifin/indicators.py`):

| Theme | Indicator | How I calculate it | Norm |
| --- | --- | --- | --- |
| Spending | Operating budget spent | Audited operating spending / adjusted budget (original if no adjustment) | 95% to 100% |
| Spending | Capital budget spent | Audited capex on new, renewed and upgraded assets / capital budget | 95% to 100% |
| Spending | Employee costs share | Employee costs / operating spending | 25% to 40% |
| Irregular expenditure | Irregular share of spending | Irregular expenditure disclosed / operating spending | 0% |
| Revenue collection | Collection rate | Cash received for rates and service charges / amounts billed | 95% or more |
| Revenue collection | Debtor days | Gross debtors at year end / billed rates and service charges x 365 | 30 days (net) |

Every indicator also has a plausible range. Some audited figures in the API are clearly reporting errors: capital spending at 19 times the budget, negative cash receipts, or irregular expenditure worth 71% of a year's spending (most likely a cumulative balance). Those values are marked "implausible" and left out of medians, charts and rankings, but they stay visible in the snapshot so nothing is hidden.

`make report` writes [reports/metrics_snapshot.md](reports/metrics_snapshot.md) with every value for every metro and year.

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
make build   # builds data/munifin.duckdb
make report  # writes reports/metrics_snapshot.md
make test    # runs the unit tests (offline, the API is mocked)
make lint    # ruff lint and format checks
```

## Next steps

- Build the Streamlit dashboard
- Write the findings brief
