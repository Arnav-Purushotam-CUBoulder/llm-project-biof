.PHONY: install lint typecheck test format web-install web-dev web-build

install:
	python -m pip install -e .[dev]

lint:
	ruff check .

typecheck:
	mypy apps/api/src packages/agent/src packages/connectors/src packages/evals/src

format:
	ruff check . --fix

test:
	pytest -q

web-install:
	cd apps/web && npm install

web-dev:
	cd apps/web && npm run dev

web-build:
	cd apps/web && npm run build
