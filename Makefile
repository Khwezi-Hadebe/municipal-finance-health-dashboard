# Municipal Finance Health Dashboard: common commands. Run `make help` for the list.

.PHONY: help setup ingest build report app test lint format clean

help:  ## Show this help
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  %-12s %s\n", $$1, $$2}'

setup:  ## Create the Python 3.12 venv and install pinned dependencies
	uv sync

ingest:  ## Download the six Municipal Money extracts into data/raw (about a minute)
	uv run python -m munifin.cli ingest

build:  ## Build the DuckDB database (raw tables, staging views, marts) from data/raw
	uv run python -m munifin.cli build

report:  ## Regenerate reports/metrics_snapshot.md from the marts
	uv run python -m munifin.cli report

app:  ## Run the Streamlit dashboard on http://localhost:8501
	uv run streamlit run app/streamlit_app.py

test:  ## Run the unit tests and the dashboard smoke tests (offline)
	uv run pytest

lint:  ## Check lint rules and formatting
	uv run ruff check .
	uv run ruff format --check .

format:  ## Auto-fix lint issues and format the code
	uv run ruff check --fix .
	uv run ruff format .

clean:  ## Remove caches (keeps downloaded data)
	rm -rf .pytest_cache .ruff_cache
