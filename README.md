# Municipal Finance Health Dashboard

I built a small, reproducible pipeline and dashboard that compares South Africa's eight metropolitan municipalities on three questions:

1. How do they spend, and do they spend what they budget?
2. How much irregular expenditure do they disclose?
3. How well do they collect the revenue they bill?

The data comes from National Treasury's [Municipal Money API](https://municipaldata.treasury.gov.za/), which is public and needs no account. The results are written up in a short [findings brief](docs/findings_brief.md).

![Dashboard overview](docs/screenshots/dashboard_overview.png)

## Why this matters

The metros (Buffalo City, Cape Town, Ekurhuleni, eThekwini, Johannesburg, Mangaung, Nelson Mandela Bay and Tshwane) are home to about 40% of South Africans and spent about R326 billion on operations in FY2024. They deliver water, electricity, refuse removal and roads, so their finances show up directly in people's lives: a metro that does not collect what it bills struggles to pay Eskom and water boards, maintain networks and build new infrastructure.

Treasury publishes every metro's audited returns, but they sit in OLAP-style "cubes" that are hard to compare side by side, and some of the figures are plainly wrong. I wanted honest, comparable indicators measured against Treasury's own norms (MFMA Circular 71), with the data problems shown rather than hidden.

## Results

The full write-up is in [docs/findings_brief.md](docs/findings_brief.md) and every number is in [reports/metrics_snapshot.md](reports/metrics_snapshot.md). In short:

- Only Cape Town reliably collects what it bills (around 100% each year). Buffalo City (75%) and Mangaung (70%) collect about three rand in every four.
- Debtor books are growing faster than billing. Nelson Mandela Bay's debtors went from R7.9 billion to R20.4 billion between FY2021 and FY2025 while billing went from R9.0 billion to R12.6 billion. No metro meets the 30-day debtor norm.
- The metros disclose about R10 billion of irregular expenditure a year. Nelson Mandela Bay has been at 9% to 13% of operating spending every year; Ekurhuleni and Cape Town are below 2%.
- Capital budgets go unspent: only Ekurhuleni consistently spends 95% to 100%, and Tshwane spent 44% in FY2024 and 31% in FY2025. Meanwhile Mangaung, Buffalo City and eThekwini overspent their operating budgets in all six years.
- Data quality is a finding in its own right: of 288 metro-year-indicator values, 51 were not reported and 14 are implausible (negative cash receipts, capital spending at 19 times the budget).

## Architecture

```mermaid
flowchart LR
    subgraph Source
        API[Municipal Money API<br/>6 cubes]
    end
    subgraph Ingest["Ingest (Python, httpx)"]
        CLIENT[client.py<br/>paging and retries] --> EXTRACT[extract.py]
    end
    subgraph Store["Warehouse (DuckDB)"]
        RAW[(raw.*)] --> STG[staging views<br/>01_staging.sql] --> MART[(marts.metro_year<br/>02_marts.sql)]
    end
    subgraph Logic["Indicators (Python)"]
        IND[indicators.py<br/>Circular 71 norms and<br/>plausibility checks]
    end
    API -->|JSON| CLIENT
    EXTRACT -->|data/raw/*.parquet| RAW
    MART --> REPO[repository.py]
    REPO --> IND
    IND --> APP[Streamlit dashboard]
    IND --> SNAP[reports/metrics_snapshot.md]
    SNAP --> BRIEF[docs/findings_brief.md]
```

| Layer | Where | What it does |
| --- | --- | --- |
| Config | `src/munifin/config.py`, `metros.py` | Settings from `.env`, the list of metros |
| Data access | `src/munifin/ingest/` | httpx client for the cubes API (paging, retries), dataset definitions, Parquet extracts |
| Storage and transforms | `src/munifin/warehouse/` | Loads Parquet into DuckDB and runs the SQL models |
| Business logic | `src/munifin/indicators.py` | Norms, statuses and plausibility checks for each indicator |
| Interfaces | `src/munifin/cli.py`, `report.py`, `app/streamlit_app.py`, `src/munifin/dashboard/` | Command line, Markdown snapshot, dashboard |

### Data

| Dataset | Cube | What I use it for |
| --- | --- | --- |
| `income_expenditure` | `incexp_v2` | Billed revenue and operating spending, actual and budget |
| `capital` | `capital_v2` | Capital spending against the capital budget |
| `cash_flow` | `cflow_v2` | Cash actually received from ratepayers |
| `uifw_expenditure` | `uifwexp` | Irregular, fruitless and wasteful, and unauthorised expenditure |
| `aged_debtors` | `aged_debtor_v2` | Debtors at year end and how old the debt is |
| `audit_opinions` | `audit_opinions` | The Auditor-General's opinion, for context |

The extracts cover the financial years 2020 to 2025 (each ends on 30 June) and total about 6,000 rows, so the whole thing runs on a laptop in about a minute. `data/` is git-ignored.

Things I learned while exploring the API, and how the code handles them:

- The line-item amounts add up exactly to the API's own revenue and spending totals, but those total lines only exist from FY2023, so I group the mSCOA items myself.
- The aged-debtor totals repeat once per customer group, so summing them naively doubles the debtor book. Staging keeps only the overall row.
- Several metros have no audited debtor return for some years. For those I use the June in-year return and record which source each figure came from.
- Some audited figures are clearly wrong. Every indicator has a plausible range; values outside it are flagged as implausible and left out of medians, charts and rankings, but they stay visible on the dashboard's data-quality tab and in the snapshot.

### Indicators and norms

| Theme | Indicator | How I calculate it | Circular 71 norm |
| --- | --- | --- | --- |
| Spending | Operating budget spent | Audited operating spending / adjusted budget (original if no adjustment) | 95% to 100% |
| Spending | Capital budget spent | Audited capex on new, renewed and upgraded assets / capital budget | 95% to 100% |
| Spending | Employee costs share | Employee costs / operating spending | 25% to 40% |
| Irregular expenditure | Irregular share of spending | Irregular expenditure disclosed / operating spending | 0% |
| Revenue collection | Collection rate | Cash received for rates and service charges / amounts billed | 95% or more |
| Revenue collection | Debtor days | Gross debtors at year end / billed rates and service charges x 365 | 30 days (net) |

## Dashboard

`make app` starts the Streamlit dashboard on http://localhost:8501.

- Pick a metro to focus on and a financial year. The year defaults to the latest one with enough audited data for every indicator (FY2024 at the moment, because FY2025 irregular expenditure is not published yet).
- Six cards show the focus metro's indicators with the norm, the change on last year and a status badge. Status is always written out, never shown by colour alone.
- Tabs for spending, irregular expenditure and revenue collection compare all eight metros: a ranked bar chart for the chosen year (closest to the norm at the top) and a line chart across years. The focus metro is drawn in the accent colour and the others in one muted tint, with the norm as a soft band.
- A data-quality tab lists every implausible value, and a method tab explains each indicator.
- If the database has not been built yet, the page shows the setup commands instead of an error.

The design uses an ice blue, ocean and aqua green palette with Space Grotesk and Inter. Every colour lives in `src/munifin/dashboard/theme.py`; `.streamlit/config.toml` mirrors four of them and a test keeps the two in sync. The layout collapses to one column on phones ([mobile screenshot](docs/screenshots/dashboard_mobile.png)).

## Tech stack

- Python 3.12, managed with uv (all versions pinned in `pyproject.toml` and `uv.lock`)
- httpx for the API client, pandas and PyArrow for extracts
- DuckDB for storage and SQL transforms
- Streamlit and Plotly for the dashboard
- pytest (including Streamlit's `AppTest`) and ruff for tests, linting and formatting

No database server, cloud account or credentials are needed. DuckDB is a single file at `data/munifin.duckdb`.

## Run it locally

You need [uv](https://docs.astral.sh/uv/) and an internet connection for the download step.

```bash
git clone <this repo> && cd 02-municipal-finance-health-dashboard
make setup   # creates .venv with Python 3.12 and the pinned dependencies
make ingest  # downloads the six extracts into data/raw (about a minute)
make build   # builds data/munifin.duckdb (raw tables, staging views, marts)
make report  # rewrites reports/metrics_snapshot.md
make app     # opens the dashboard on http://localhost:8501
```

Other commands:

```bash
make test    # offline tests: API client (mocked), SQL models, indicators, report, dashboard
make lint    # ruff lint and format checks
make format  # auto-fix and format
make help    # list every command
```

Optional settings (API URL, data folder, year range, timeout) are documented in `.env.example`. Copy it to `.env` to change them.

## Project structure

```
app/streamlit_app.py           page layout only
src/munifin/
  config.py, metros.py         settings and the eight metros
  ingest/                      API client, dataset definitions, extract to Parquet
  warehouse/                   DuckDB build step and the two SQL model files
  indicators.py                norms, statuses, plausibility checks
  repository.py                read-only access to the marts
  report.py                    writes reports/metrics_snapshot.md
  dashboard/                   theme tokens, HTML components, charts, data shaping
  cli.py                       ingest | build | report
tests/                         pytest suite with a hand-checked fixture warehouse
docs/findings_brief.md         the written findings
reports/metrics_snapshot.md    generated numbers behind the brief
```

## Next steps

- Break debtors down by customer group (households, businesses, government) to see who is not paying. The `aged_debtor_v2` cube already has this.
- Add the grants cubes to see how much of each metro's capital programme is funded by national grants, and whether unspent grants explain the capital underspending.
- Add population from Stats SA to show spending and debt per resident.
- Extend to the secondary cities and district municipalities, where the problems are often worse.
- Schedule `make ingest build report` to run monthly so the snapshot updates when Treasury publishes new audited returns.

See [NEXT_STEPS.md](NEXT_STEPS.md) for the manual steps still open on this project.
