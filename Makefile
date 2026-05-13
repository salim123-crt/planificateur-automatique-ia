# ShiftSync Makefile
# Usage: make <command>

.PHONY: up down build logs logs-worker shell makemigrations migrate migrate-down migrate-history reset-db test local-api format lint

# Docker

up:
	docker compose up

build:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f api

logs-worker:
	docker compose logs -f worker

shell:
	docker compose exec api bash

# Database

makemigrations:
	docker compose exec api alembic revision --autogenerate -m "$(msg)"

migrate:
	docker compose exec api alembic upgrade head

migrate-down:
	docker compose exec api alembic downgrade -1

migrate-history:
	docker compose exec api alembic history

reset-db:
	docker compose down -v
	docker compose up -d db
	sleep 3
	docker compose up -d
	sleep 5
	docker compose exec api alembic upgrade head
	@echo "DB reset complete"

# Local development

test:
	PYTHONPATH=backend DEBUG=true pytest backend/tests -v

local-api:
	PYTHONPATH=backend DEBUG=true uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Code quality

format:
	docker compose exec api black app/
	docker compose exec api isort app/

lint:
	docker compose exec api flake8 app/
