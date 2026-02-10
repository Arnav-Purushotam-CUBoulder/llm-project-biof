# BioF Research OS

BioF is a production-style biomedical AI research platform that turns complex natural-language questions into **citation-backed answers**, **executive research briefs**, and **live benchmark scorecards**.

Repository: https://github.com/Arnav-Purushotam-CUBoulder/llm-project-biof

## Recruiter fast-read

- Built a full-stack AI system (FastAPI + Next.js) with hybrid RAG, graph reasoning, streaming responses, and benchmark-grade observability.
- Added an **Executive Brief Studio** that transforms evidence into structured, exportable markdown reports for instant stakeholder updates.
- Added a **Benchmark Scoreboard** with objective retrieval recall, faithfulness, citation-density, latency metrics, and auto-generated quality grade.
- Productionized with CI, typed Python, integration tests, frontend tests, and GitHub Pages deployment for demo visibility.

## Why this project matters

Researchers can spend 20-40 minutes collecting and organizing evidence for one high-complexity question. BioF compresses that workflow into a single interface with auditable evidence traces and reusable summaries.

## Visual Walkthrough

### 1. Full product showcase (desktop)

![BioF product showcase desktop](docs/assets/app-showcase-desktop.png)

### 2. Mobile responsive interface

![BioF product showcase mobile](docs/assets/app-showcase-mobile.png)

### 3. System architecture overview

![BioF architecture overview](docs/assets/architecture-overview.png)

### 4. Live API documentation

![BioF API docs](docs/assets/api-docs.png)

## Standout capabilities

- Multi-source ingestion (`.txt`, `.md`, `.csv`, `.pdf`, `.docx`, web pages)
- Hybrid retrieval (lexical + vector) over SQL chunks plus Qdrant sync
- Graph evidence lookup with Neo4j + in-memory fallback
- Tool-routed chat agent (`auto`, `retrieval`, `graph`, `analytics`, `blended`)
- SSE streaming responses with citation/confidence final payload
- **Research Brief Studio**: executive summary + key findings + graph signals + markdown export
- **Benchmark Scoreboard**: overall recall, pass rate, faithfulness, citation density, latency, grade
- Session memory and query logging for auditability
- Worker-based ingestion tasks (Celery + Redis)
- Observability hooks: request IDs, Prometheus metrics, OpenTelemetry tracing

## Tech stack

### Backend

- Python 3.14
- FastAPI + Pydantic v2
- SQLAlchemy + Alembic
- PostgreSQL + `pgvector`
- Qdrant
- Neo4j
- Redis + Celery

### AI and retrieval

- Agent orchestrator with intent routing and tool composition
- Retrieval/eval modules in `packages/agent` and `packages/evals`
- Optional AI extensions via `.[ai]` (`LlamaIndex`, `PydanticAI`)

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
  API --> Brief[Research Brief API]
  API --> Eval[Benchmark API]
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

### 5. Local API auth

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
- `POST /api/v1/brief/generate`
- `POST /api/v1/evals/benchmark`

## Quality gates

Backend:

```bash
source .venv/bin/activate
ruff check .
mypy apps/api/src packages/agent/src packages/connectors/src packages/evals/src
pytest -q
```

Frontend:

```bash
cd apps/web
npm run lint
npm run test -- --run
npm run build
```

## GitHub Pages deploy

Frontend deploy workflow: `.github/workflows/deploy-pages.yml`

Expected URL:

```text
https://arnav-purushotam-cuboulder.github.io/llm-project-biof/
```

## Resume-ready impact bullets

- Engineered a full-stack biomedical AI platform with hybrid retrieval + graph reasoning across SQL, vector, and knowledge-graph stores.
- Built an executive briefing pipeline that auto-generates stakeholder-ready markdown reports with linked evidence, confidence, and time-saved estimates.
- Implemented benchmark-driven quality scoring (recall, faithfulness, citation density, latency, grade) and surfaced it in a live frontend scoreboard.
- Shipped with production quality gates: typed services, integration tests, frontend unit tests, CI workflows, and public GitHub Pages demo.
