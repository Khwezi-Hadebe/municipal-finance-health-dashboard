# Screenshots

Captured from the running dashboard (`make app`) with data pulled on 7 December 2026.

| File | What it shows | Status |
| --- | --- | --- |
| `dashboard_overview.png` | Hero, controls, the six indicator cards for Cape Town in FY2024 and the capital budget charts | Captured |
| `dashboard_mobile.png` | The same page at 400 px wide (cards stack into one column) | Captured |
| `tab_irregular.png` | Irregular expenditure tab with the rand totals chart | To capture by hand |
| `tab_revenue.png` | Revenue collection tab with Mangaung or Buffalo City in focus | To capture by hand |
| `tab_data_quality.png` | Data quality tab listing the implausible values | To capture by hand |
| `empty_state.png` | The page before `make ingest build`, showing the setup commands | To capture by hand |

To capture the remaining ones: run `make app`, choose the tab, and use your browser's full-page screenshot (in Chrome: DevTools, then Cmd+Shift+P, "Capture full size screenshot"). For the empty state, temporarily point `MUNIFIN_DATA_DIR` at an empty folder.
