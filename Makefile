SHELL := /bin/bash
.DEFAULT_GOAL := help
.RECIPEPREFIX := >

.PHONY: help venv up seed dbt-build test down lint clean

help: ## Show this help
> @grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

venv: .venv/.installed

.venv/.installed: requirements.txt
> python3 -m venv .venv
> .venv/bin/pip install --quiet --upgrade pip
> .venv/bin/pip install --quiet -r requirements.txt
> @touch .venv/.installed

up: venv ## Start SeaweedFS, Postgres, Nessie, and Trino
> bash scripts/up.sh

seed: ## Generate raw Parquet and load Iceberg raw tables
> docker compose --profile tools run --rm seed

dbt-build: ## Run dbt build
> docker compose --profile tools run --rm dbt build

test: venv ## Run seed, dbt build/docs, and pytest checks
> bash scripts/smoke-test.sh

down: ## Stop the lab and remove volumes
> bash scripts/down.sh

lint: ## Validate shell and Python syntax
> bash scripts/lint.sh

clean: ## Remove local venv and runtime data
> rm -rf .venv .runtime
