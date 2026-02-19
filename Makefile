# ╔══════════════════════════════════════════════════════════════════════════╗
# ║                        VogSnap – Developer Makefile                     ║
# ╚══════════════════════════════════════════════════════════════════════════╝

.DEFAULT_GOAL := help
SHELL         := /bin/bash
PYTHON        ?= python3
PIP           ?= pip3

# ── Colours ───────────────────────────────────────────────────────────────────
RESET  := \033[0m
BOLD   := \033[1m
GREEN  := \033[32m
YELLOW := \033[33m
CYAN   := \033[36m

# ─────────────────────────────────────────────────────────────────────────────
# help
# ─────────────────────────────────────────────────────────────────────────────
.PHONY: help
help: ## Show this help message
	@printf "\n$(BOLD)$(CYAN)VogSnap — available targets$(RESET)\n\n"
	@awk 'BEGIN {FS = ":.*##"} /^[a-zA-Z_-]+:.*##/ { printf "  $(GREEN)%-20s$(RESET) %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
	@echo ""

# ─────────────────────────────────────────────────────────────────────────────
# setup
# ─────────────────────────────────────────────────────────────────────────────
.PHONY: install install-api install-scraper install-mobile

install: install-api install-scraper install-mobile ## Install all dependencies

install-api: ## Install backend (API) Python dependencies
	@printf "$(YELLOW)▶ Installing API dependencies…$(RESET)\n"
	PYTHONPATH=. $(PIP) install -r apps/api/requirements.txt

install-scraper: ## Install scraper Python dependencies
	@printf "$(YELLOW)▶ Installing scraper dependencies…$(RESET)\n"
	PYTHONPATH=. $(PIP) install -r apps/scraper/requirements.txt
	playwright install chromium

install-mobile: ## Install mobile (Expo) dependencies
	@printf "$(YELLOW)▶ Installing mobile dependencies…$(RESET)\n"
	cd apps/mobile && npm install

.PHONY: env
env: ## Copy .env.example → .env (skips if .env already exists)
	@if [ ! -f .env ]; then cp .env.example .env && printf "$(GREEN)✔ .env created from .env.example$(RESET)\n"; \
	else printf "$(YELLOW)⚠  .env already exists — skipping$(RESET)\n"; fi

# ─────────────────────────────────────────────────────────────────────────────
# run (local, without Docker)
# ─────────────────────────────────────────────────────────────────────────────
.PHONY: dev run-api run-scraper run-mobile build-index

dev: ## Start API in hot-reload mode (requires .env)
	@printf "$(CYAN)▶ Starting API dev server on :8000…$(RESET)\n"
	PYTHONPATH=. uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

run-api: ## Start API in production mode
	@printf "$(CYAN)▶ Starting API on :8000…$(RESET)\n"
	PYTHONPATH=. uvicorn apps.api.main:app --host 0.0.0.0 --port 8000

run-mobile: ## Start Expo dev server
	@printf "$(CYAN)▶ Starting Expo dev server…$(RESET)\n"
	cd apps/mobile && npx expo start

run-scraper: ## Run the full scraper pipeline once
	@printf "$(CYAN)▶ Running scraper pipeline…$(RESET)\n"
	PYTHONPATH=. $(PYTHON) -m apps.scraper.main

build-index: ## Build CLIP + FAISS index from MongoDB products
	@printf "$(CYAN)▶ Building FAISS search index…$(RESET)\n"
	PYTHONPATH=. $(PYTHON) services/image_search/extract_features.py

# ─────────────────────────────────────────────────────────────────────────────
# Docker
# ─────────────────────────────────────────────────────────────────────────────
.PHONY: docker-build docker-up docker-down docker-logs scrape

docker-build: ## Build all Docker images
	docker compose build

docker-up: ## Start MongoDB + API containers
	docker compose up -d mongodb api

docker-down: ## Stop and remove containers
	docker compose down

docker-logs: ## Tail container logs
	docker compose logs -f

scrape: ## Run the scraper as a one-shot Docker container
	docker compose --profile scraper run --rm scraper

# ─────────────────────────────────────────────────────────────────────────────
# code quality
# ─────────────────────────────────────────────────────────────────────────────
.PHONY: lint format typecheck

lint: ## Run ruff linter across the whole codebase
	ruff check packages/ apps/api/ apps/scraper/ services/

format: ## Auto-format Python code with ruff
	ruff format packages/ apps/api/ apps/scraper/ services/

typecheck: ## Run pyright type checks
	pyright packages/ apps/api/ apps/scraper/ services/

# ─────────────────────────────────────────────────────────────────────────────
# misc
# ─────────────────────────────────────────────────────────────────────────────
.PHONY: clean

clean: ## Remove Python caches and build artefacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	@printf "$(GREEN)✔ Cleaned$(RESET)\n"
