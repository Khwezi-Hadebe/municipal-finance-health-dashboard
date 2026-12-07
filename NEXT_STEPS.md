# Next steps for Ziyanda

Everything in this project ran locally on 7 December 2026: the live download from the Municipal Money API, the DuckDB build, the report, all tests, lint, and the dashboard (checked in a headless browser at desktop and phone widths). Nothing was deployed and no accounts were created.

## Accounts and credentials

None needed. The Municipal Money API is public, DuckDB is a local file, and there is no `.env` secret. `.env.example` only holds optional overrides.

## Before pushing

1. Push the five commits one at a time, in order:
   1. `chore: set up project skeleton, tooling and README outline`
   2. `feat: ingest Municipal Money cubes for the eight metros`
   3. `feat: build DuckDB marts and Circular 71 indicators with data-quality checks`
   4. `feat: add Streamlit dashboard comparing the metros against Circular 71 norms`
   5. `docs: add findings brief, final README and screenshots`
2. On a fresh clone, run `make setup ingest build report test app` once to confirm it works end to end on your machine. The download takes about a minute.
3. Read `docs/findings_brief.md` in full and make sure you are comfortable defending every claim in an interview. Each number can be traced to `reports/metrics_snapshot.md`.

## Screenshots to capture

Two are in `docs/screenshots/` already. Capture these by hand (see `docs/screenshots/README.md` for how):

- `tab_irregular.png`: Irregular expenditure tab
- `tab_revenue.png`: Revenue collection tab with Mangaung or Buffalo City in focus
- `tab_data_quality.png`: Data quality tab
- `empty_state.png`: the page before the data is downloaded

My automated browser could not switch Streamlit tabs, so these were not captured. The tabs themselves are covered by the `AppTest` smoke tests and were run for every metro and year against the real data without errors.

## Things I could not verify

- Circular 71 norms. I used the commonly cited norms (collection rate 95%, net debtor days 30, capital and operating budget implementation 95% to 100%, employee costs 25% to 40%, irregular expenditure 0%). Check them against the circular itself before quoting them as Treasury's exact wording.
- Which debtor figure is right for Johannesburg. The audited FY2020 and FY2021 returns show about R7 billion; the FY2023 and FY2024 June returns show R48 billion and R57 billion. The brief treats Johannesburg's debtor days as uncertain.
- Whether eThekwini's FY2025 collection rate (63%) is real. It passes the plausibility check but follows three years of clearly broken cash-flow figures.
- Buffalo City's FY2022 irregular expenditure (R6.5 billion, 71% of spending). I treat it as a cumulative balance and leave it out; the Auditor-General's report for that year would confirm.
- Google Fonts (Space Grotesk and Inter) load from the internet. Offline, the dashboard falls back to the system sans-serif font.

## Optional improvements

- Re-run `make ingest build report` after Treasury publishes FY2025 irregular expenditure (usually early in the following calendar year), then update the brief's numbers.
- The ideas under "Next steps" in the README (debtors by customer group, grants, per-resident figures, more municipalities).
