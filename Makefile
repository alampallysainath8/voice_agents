.PHONY: help setup sync backend frontend dev test lint format clean

help:
	@echo "NovaMart Voice AI - Available targets:"
	@echo "  make setup      Install Python 3.12 via uv and sync dependencies"
	@echo "  make sync       Sync Python and frontend dependencies"
	@echo "  make backend    Run FastAPI backend server (port 8000)"
	@echo "  make frontend   Run React/Vite frontend dev server (port 5173)"
	@echo "  make test       Run backend pytest suite"
	@echo "  make lint       Run Ruff linter"
	@echo "  make format     Format Python code with Ruff"
	@echo "  make clean      Remove caches and local artifacts"

setup:
	uv python install 3.12
	uv sync --extra dev

sync:
	uv sync --extra dev
	cd frontend && npm install

backend:
	uv run uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload

frontend:
	cd frontend && npm run dev

test:
	uv run pytest

lint:
	uv run ruff check backend

format:
	uv run ruff format backend

clean:
	rm -rf .pytest_cache .ruff_cache __pycache__ backend/**/__pycache__ frontend/dist

