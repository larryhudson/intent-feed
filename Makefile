.PHONY: dev install lint format clean

# Development server (auto-reload enabled, network accessible)
dev:
	uv run flask --app main:app run --debug --host=0.0.0.0 --port=5001

# Install dependencies
install:
	uv sync

# Lint code
lint:
	uv run ruff check intent/

# Format code
format:
	uv run ruff check intent/ --fix
	uv run ruff format intent/

# Clean up cache and temporary files
clean:
	rm -rf .mypy_cache/
	rm -rf __pycache__/
	rm -rf intent/__pycache__/
	rm -f intent_feed.db