# PawPortal Makefile
.PHONY: help install test test-unit test-integration test-coverage lint format clean setup-db run

help: ## Show this help message
	@echo "PawPortal Development Commands"
	@echo "=============================="
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt

setup-db: ## Setup database (requires RDS connection)
	python setup_database.py

test: ## Run all tests
	pytest tests/ -v

test-unit: ## Run unit tests only
	pytest tests/unit/ -v -m unit

test-integration: ## Run integration tests only
	pytest tests/integration/ -v -m integration

test-coverage: ## Run tests with coverage report
	pytest tests/ -v --cov=. --cov-report=html --cov-report=term-missing --cov-fail-under=80

coverage-badge: ## Generate coverage badge
	pytest tests/unit/test_database_config.py tests/unit/test_login_logic.py --cov=. --cov-report=xml
	coverage-badge -f -o coverage.svg

test-fast: ## Run fast tests only (exclude slow tests)
	pytest tests/ -v -m "not slow"

lint: ## Run linting checks
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=127 --statistics

format: ## Format code with black and isort
	black .
	isort .

clean: ## Clean up temporary files
	rm -rf __pycache__/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	rm -rf coverage.xml
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

run: ## Run the PawPortal application
	python main.py

test-login: ## Test login functionality
	python test_login.py

setup-venv: ## Create and setup virtual environment
	python3 -m venv venv
	@echo "Virtual environment created. Run 'source venv/bin/activate' to activate it."

install-dev: ## Install development dependencies
	pip install -r requirements.txt
	pip install flake8 black isort mypy bandit safety

ci-test: ## Run CI tests (same as GitHub Actions)
	pytest tests/ -v --cov=. --cov-report=xml --cov-report=html --cov-fail-under=80
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	black --check --diff .
	isort --check-only --diff .

security-check: ## Run security checks
	bandit -r . -f json -o bandit-report.json
	safety check --json --output safety-report.json

build: ## Build the application package
	mkdir -p dist
	cp -r *.py dist/
	cp -r assets dist/
	cp requirements.txt dist/
	cp -r tests dist/
	tar -czf pawportal-dist.tar.gz dist/
	@echo "Build package created: pawportal-dist.tar.gz"
