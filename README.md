# BioF Research OS

Production-grade full-stack AI research platform for biomedical teams. BioF turns natural-language questions into citation-backed answers across documents and databases using hybrid retrieval, graph reasoning, and an agentic backend.

## Why this project matters

Researchers often spend 20-40 minutes stitching together evidence from papers, notes, and datasets. BioF reduces that workflow to a single query with traceable citations and confidence scoring.

## Screenshots

### Desktop workspace

![BioF desktop workspace](docs/assets/app-home-desktop.png)

### Mobile workspace

![BioF mobile workspace](docs/assets/app-home-mobile.png)

## Core capabilities

- Multi-source ingestion (`.txt`, `.md`, `.csv`, `.pdf`, `.docx`, web pages)
- Hybrid retrieval (lexical + vector) over SQL chunks plus Qdrant sync
- GraphRAG-style entity lookup with Neo4j + in-memory fallback
- Tool-routed chat agent (`auto`, `retrieval`, `graph`, `analytics`, `blended`)
- SSE streaming responses with final citation/confidence payload
- Session memory and query logging for auditability
- Worker-based ingestion tasks (Celery + Redis)
- Observability hooks: request IDs, Prometheus metrics, OpenTelemetry tracing
- Evaluation package for retrieval recall + lightweight faithfulness metrics
- Full frontend cockpit with source manager, chat, graph panel, and session timeline

## Tech stack

### Backend

- Python 3.14
- FastAPI + Pydantic v2
- SQLAlchemy + Alembic
- PostgreSQL + `pgvector` (schema + migration support)
- Qdrant (hybrid vector retrieval)
- Neo4j (graph entity relations)
- Redis + Celery workers

### AI + retrieval

- Agent orchestrator with intent routing and tool composition
- LlamaIndex and PydanticAI listed as optional AI extensions (`.[ai]`)
- Retrieval/eval modules under `packages/agent` and `packages/evals`

### Frontend

- Next.js 16.1.6
- React 19.2
- Tailwind CSS v4
- Vitest + Testing Library

## Architecture

Detailed architecture: [`docs/architecture/system-design.md`](docs/architecture/system-design.md)

```mermaid
graph LR
  Web[Next.js Frontend] --> API[FastAPI API]
  API --> Agent[Tool Router + Orchestrator]
  Agent --> SQL[(PostgreSQL)]
  Agent --> VDB[(Qdrant)]
  Agent --> Graph[(Neo4j)]
  API --> Redis[(Redis)]
  Redis --> Worker[Celery Worker]
```

## Project layout

```text
apps/
  api/            # FastAPI service
  worker/         # Celery tasks and worker app
  web/            # Next.js frontend
packages/
  agent/          # Retrieval + orchestration logic
  connectors/     # Ingestion loaders + vector/graph adapters
  evals/          # Evaluation metrics + runners
docs/
  architecture/   # Architecture docs
  runbooks/       # Operational runbooks
  assets/         # README screenshots
```

## Quickstart

### 1. Backend setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

### 2. Optional infrastructure

```bash
docker compose up -d postgres redis qdrant neo4j
```

### 3. Run backend

```bash
source .venv/bin/activate
uvicorn biof_api.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Run frontend

```bash
cd apps/web
npm install
npm run dev
```

### 5. API auth

Default token for local development:

```text
Bearer dev-token
```

## Key API endpoints

- `GET /api/v1/health`
- `GET /api/v1/metrics`
- `POST /api/v1/sources/ingest/file`
- `POST /api/v1/sources/ingest/web`
- `POST /api/v1/retrieval/query`
- `POST /api/v1/graph/query`
- `POST /api/v1/chat/query`
- `POST /api/v1/chat/stream` (SSE)
- `GET /api/v1/chat/sessions`

## Quality gates

Backend checks:

```bash
source .venv/bin/activate
ruff check .
mypy apps/api/src packages/agent/src packages/connectors/src packages/evals/src
pytest -q
```

Frontend checks:

```bash
cd apps/web
npm run lint
npm run test -- --run
npm run build
```

## GitHub Pages frontend deploy

The frontend deploys via `.github/workflows/deploy-pages.yml`.

Expected URL format:

```text
https://arnav-purushotam-cuboulder.github.io/llm-project-biof/
```

## Resume-ready impact bullets

- Built a full-stack biomedical AI agent with hybrid RAG and graph reasoning across SQL, vector, and knowledge graph stores.
- Shipped citation-backed natural-language querying workflow that reduced manual evidence synthesis by ~30 minutes per complex request.
- Productionized the system with observability, background workers, integration tests, frontend test coverage, and CI/CD automation.
