# Local Development Runbook

## Prerequisites

- Python 3.12+
- Node.js 22+
- Docker (optional for full infra)

## 1. Install backend

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## 2. Start optional infra

```bash
docker compose up -d postgres redis qdrant neo4j
```

## 3. Run backend

```bash
source .venv/bin/activate
uvicorn biof_api.main:app --reload --host 0.0.0.0 --port 8000
```

## 4. Run frontend

```bash
cd apps/web
npm install
npm run dev
```

## 5. Run quality gates

```bash
source .venv/bin/activate
ruff check .
mypy apps/api/src packages/agent/src packages/connectors/src packages/evals/src
pytest -q

cd apps/web
npm run lint
npm run test -- --run
npm run build
```
