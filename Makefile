SHELL := /bin/bash
.DEFAULT_GOAL := help
PYTHON := .venv/bin/python
PORT ?= 8080
RELOAD ?= 1
INSTANCE := app-$(shell printf '%s' "$(CURDIR)" | cksum | cut -d ' ' -f 1)
COMPOSE := docker compose -p $(INSTANCE) -f compose.dev.yaml
WHEEL = $(shell "$(PYTHON)" scripts/wheel_path.py)
WATCH := $(if $(filter 0,$(RELOAD)),,--watch src)

.PHONY: help setup build check verify test-wheel dev dev-down install
help: ## Show local development commands
	@awk 'BEGIN {FS = ":.*## "} /^[a-z-]+:.*## / {printf "  %-12s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

setup: ## Install the pinned Service and this App editable
	uv sync


build: ## Build a wheel and source distribution
	uv build --wheel --sdist

check: ## Check Python formatting and lint
	uv run --no-sync ruff check src tests scripts
	uv run --no-sync ruff format --check src tests scripts

verify: setup ## Build and test the wheel in a separate environment
	$(MAKE) build check
	$(MAKE) test-wheel

test-wheel: ## Test a built wheel without changing the editable environment (WHEEL=...)
	@set -e; env_dir=$$(mktemp -d); trap 'rm -rf "$$env_dir"' EXIT; \
	uv venv --python 3.13 "$$env_dir"; \
	uv pip install --python "$$env_dir/bin/python" "$(WHEEL)" 'pytest>=8,<10'; \
	"$$env_dir/bin/python" -m pytest tests -q

dev: setup ## Run Service and watch this App's sources (PORT=8080 RELOAD=1)
	@mkdir -p .a13n-dev
	$(COMPOSE) up -d --wait --wait-timeout 60
	@set -e; \
	pg=$$($(COMPOSE) port postgres 5432); \
	redis=$$($(COMPOSE) port redis 6379); \
	for name in $${!A13N_@}; do unset "$$name"; done; \
	A13N_SERVER__HOST=127.0.0.1 A13N_SERVER__PORT=$(PORT) \
	A13N_SERVER__PUBLIC_URL=http://$(INSTANCE).localhost:$(PORT) \
	A13N_SERVER__CONTROL_URL=http://127.0.0.1:$(PORT) \
	A13N_DATABASE__URL=postgresql+psycopg://app_dev:app_dev@$$pg/app_dev \
	A13N_REDIS__URL=redis://$$redis/0 \
	exec .venv/bin/a13n-service --config service.dev.toml apps dev saurlax.paseo $(WATCH) $(FRONTEND)

dev-down: ## Stop development containers without deleting their data
	$(COMPOSE) down

install: build ## Install the wheel into an existing compatible host (HOST_PYTHON=/path/to/python)
	@test -n "$(HOST_PYTHON)" || { echo 'Set HOST_PYTHON to the Service environment Python'; exit 1; }
	uv pip install --python "$(HOST_PYTHON)" --no-deps --reinstall "$(WHEEL)"
