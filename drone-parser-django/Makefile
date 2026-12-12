# Makefile for Drone Parser Django project
# Usage: make <target>

.PHONY: help install dev run migrate makemigrations shell test lint format \
        celery celery-beat redis clean superuser collectstatic \
        docker-build docker-up docker-down fixtures backup import

# Colors for terminal output
BLUE := \033[34m
GREEN := \033[32m
YELLOW := \033[33m
RESET := \033[0m

# Python and Django settings
PYTHON := python
MANAGE := $(PYTHON) manage.py
VENV := venv

help: ## Show this help message
	@echo "$(BLUE)Drone Parser Django - Development Commands$(RESET)"
	@echo ""
	@echo "$(GREEN)Usage:$(RESET) make <target>"
	@echo ""
	@echo "$(YELLOW)Targets:$(RESET)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-18s$(RESET) %s\n", $$1, $$2}'

# =============================================================================
# Installation & Setup
# =============================================================================

install: ## Install all dependencies
	$(PYTHON) -m pip install --upgrade pip
	pip install -e ".[dev]"

venv: ## Create virtual environment
	$(PYTHON) -m venv $(VENV)
	@echo "$(GREEN)Virtual environment created. Activate with:$(RESET)"
	@echo "  source $(VENV)/bin/activate"

setup: venv install migrate superuser ## Complete project setup (venv, install, migrate, superuser)
	@echo "$(GREEN)Setup complete!$(RESET)"
	@echo "Run 'make dev' to start the development server"

# =============================================================================
# Development Server
# =============================================================================

dev: ## Start development server with hot reload
	$(MANAGE) runserver

run: dev ## Alias for dev

run-public: ## Start server accessible on network
	$(MANAGE) runserver 0.0.0.0:8000

# =============================================================================
# Database
# =============================================================================

migrate: ## Run database migrations
	$(MANAGE) migrate

makemigrations: ## Create new migrations
	$(MANAGE) makemigrations

migrations: makemigrations migrate ## Create and run migrations

shell: ## Open Django shell (with shell_plus if available)
	$(MANAGE) shell_plus 2>/dev/null || $(MANAGE) shell

dbshell: ## Open database shell
	$(MANAGE) dbshell

flush: ## Flush the database (WARNING: deletes all data)
	@echo "$(YELLOW)WARNING: This will delete all data!$(RESET)"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ] && $(MANAGE) flush --no-input

reset-db: ## Reset database (drop, recreate, migrate)
	@echo "$(YELLOW)WARNING: This will delete all data!$(RESET)"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ] && \
		rm -f db.sqlite3 && \
		$(MANAGE) migrate && \
		echo "$(GREEN)Database reset complete$(RESET)"

# =============================================================================
# User Management
# =============================================================================

superuser: ## Create a superuser
	$(MANAGE) createsuperuser

# =============================================================================
# Testing & Quality
# =============================================================================

test: ## Run all tests
	pytest

test-cov: ## Run tests with coverage report
	pytest --cov=apps --cov-report=html
	@echo "$(GREEN)Coverage report: htmlcov/index.html$(RESET)"

test-fast: ## Run tests without slow tests
	pytest -m "not slow"

lint: ## Run linters (ruff, mypy)
	ruff check apps/
	mypy apps/

format: ## Format code with black and isort
	black apps/
	isort apps/

check: lint test ## Run linters and tests

# =============================================================================
# Celery
# =============================================================================

celery: ## Start Celery worker
	celery -A config worker -l INFO

celery-beat: ## Start Celery beat scheduler
	celery -A config beat -l INFO

celery-flower: ## Start Celery Flower monitoring (requires flower)
	celery -A config flower --port=5555

celery-all: ## Start Celery worker with beat
	celery -A config worker -l INFO -B

# =============================================================================
# Redis
# =============================================================================

redis: ## Start Redis server (macOS)
	redis-server

redis-cli: ## Open Redis CLI
	redis-cli

redis-flush: ## Flush Redis cache
	redis-cli FLUSHALL

# =============================================================================
# Static Files
# =============================================================================

collectstatic: ## Collect static files
	$(MANAGE) collectstatic --no-input

# =============================================================================
# Fixtures & Data
# =============================================================================

fixtures: ## Load initial fixture data
	$(MANAGE) loaddata apps/shop/fixtures/print_options.json
	$(MANAGE) loaddata apps/shop/fixtures/products.json
	@echo "$(GREEN)Fixtures loaded$(RESET)"

dumpdata: ## Dump current data to fixtures
	$(MANAGE) dumpdata shop.printsize shop.printmaterial shop.frameoption --indent 2 > apps/shop/fixtures/print_options.json
	$(MANAGE) dumpdata shop.product --indent 2 > apps/shop/fixtures/products.json
	@echo "$(GREEN)Data dumped to fixtures$(RESET)"

# =============================================================================
# Backup & Import Scripts
# =============================================================================

backup: ## Run backup using shell scripts
	@echo "$(YELLOW)Starting backup...$(RESET)"
	$(MANAGE) run_backup

import: ## Run drone import script
	@echo "$(YELLOW)Running drone import...$(RESET)"
	$(MANAGE) run_import

import-dry: ## Dry run of drone import
	@echo "$(YELLOW)Dry run of drone import...$(RESET)"
	../scripts/drone-import-smart.sh --dry-run

# =============================================================================
# Docker
# =============================================================================

docker-build: ## Build Docker images
	docker-compose build

docker-up: ## Start Docker containers
	docker-compose up -d

docker-down: ## Stop Docker containers
	docker-compose down

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-shell: ## Open shell in web container
	docker-compose exec web bash

docker-migrate: ## Run migrations in Docker
	docker-compose exec web python manage.py migrate

# =============================================================================
# Cleanup
# =============================================================================

clean: ## Remove cached files and build artifacts
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name ".coverage" -delete 2>/dev/null || true
	rm -rf dist/ build/ *.egg-info/ 2>/dev/null || true
	@echo "$(GREEN)Cleanup complete$(RESET)"

clean-migrations: ## Remove all migration files (except __init__.py)
	@echo "$(YELLOW)WARNING: This will delete all migration files!$(RESET)"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ] && \
		find apps/*/migrations -name "*.py" ! -name "__init__.py" -delete && \
		echo "$(GREEN)Migration files deleted$(RESET)"

# =============================================================================
# Utility
# =============================================================================

urls: ## Show all URL patterns
	$(MANAGE) show_urls 2>/dev/null || echo "Install django-extensions for show_urls"

check-deploy: ## Check deployment readiness
	$(MANAGE) check --deploy

secret-key: ## Generate a new secret key
	$(PYTHON) -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# =============================================================================
# Composite Commands
# =============================================================================

fresh: clean install migrate fixtures ## Clean install with fixtures
	@echo "$(GREEN)Fresh install complete$(RESET)"

update: ## Pull changes and update dependencies
	git pull
	pip install -e ".[dev]"
	$(MANAGE) migrate
	$(MANAGE) collectstatic --no-input
	@echo "$(GREEN)Update complete$(RESET)"
