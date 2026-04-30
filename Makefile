.PHONY: dev test lint format build publish publish-test clean clean-dist shell help bump-version

# Load env vars from .env if present (e.g., PYPI token).
-include .env
export

# ── Development ─────────────────────────────────────────────

dev:  ## Install the package in editable mode with dev dependencies
	uv sync
	uv pip install -e ".[dev]"

test:  ## Run the test suite
	uv run python -m pytest tests/ -v

test-cov:  ## Run tests with coverage report
	uv run python -m pytest tests/ -v --cov=zeptomail --cov-report=term-missing

lint:  ## Run linter (ruff)
	uv run python -m ruff check src/ tests/

format:  ## Auto-format code (ruff)
	uv run python -m ruff format src/ tests/
	uv run python -m ruff check --fix src/ tests/

shell:  ## Start an IPython shell with the package loaded
	uv run ipython

# ── Build & Publish ─────────────────────────────────────────

build: clean-dist  ## Build sdist and wheel
	uv run python -m build

publish: clean-dist bump-version  ## Publish to PyPI
# 	uv publish
	uv run python -m build
	uv run twine upload dist/* -u __token__ -p "$$password"

publish-test: build  ## Publish to TestPyPI
	uv publish --index testpypi

bump-version:  ## Bump package version (asks patch/minor/major)
	uv run python scripts/bump_version.py --mode ask --default patch

# ── Cleanup ─────────────────────────────────────────────────

clean-dist:  ## Remove build artifacts
	rm -rf dist/ build/ src/*.egg-info
# 	uv run rm -rf dist build

clean: clean-dist  ## Remove all generated files
	rm -rf .venv/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -f .coverage
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# ── Help ────────────────────────────────────────────────────

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'
