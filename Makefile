.PHONY: install test lint format api web

install:
	cd backend && uv sync
	cd frontend && npm ci

test:
	cd backend && uv run pytest -q

lint:
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run lint && npx tsc --noEmit

format:
	cd backend && uv run ruff format . && uv run ruff check --fix .

api:
	cd backend && uv run uvicorn clipbot.api:app --reload

web:
	cd frontend && npm run dev
