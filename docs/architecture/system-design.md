# System Architecture

![BioF architecture overview](../assets/architecture-overview.png)

## High-level components

```mermaid
graph TD
    U[Researcher UI\nNext.js Frontend] -->|REST + SSE| API[FastAPI Backend]
    API --> ORCH[Agent Orchestrator\nIntent Router]
    ORCH --> RET[Hybrid Retrieval]
    ORCH --> GRA[Graph Query Service]
    ORCH --> ANA[Analytics Service]

    API --> BRIEF[Research Brief Service\nExecutive summary + markdown export]
    API --> EVAL[Benchmark Service\nRecall + faithfulness + grade]

    API --> DB[(PostgreSQL + pgvector)]
    RET --> QDR[(Qdrant)]
    GRA --> NEO[(Neo4j)]
    API --> RED[(Redis)]
    RED --> WORK[Celery Worker]

    WORK --> ING[Ingestion Pipeline]
    ING --> DB
    ING --> QDR
    ING --> NEO

    API --> OBS[OpenTelemetry + Prometheus]
    EVAL --> GOLD[Golden Eval Cases]
```

## Retrieval and brief flow

1. Source ingestion parses input documents (`txt`, `md`, `csv`, `pdf`, `docx`, web pages).
2. Content is chunked and embedded with deterministic local embeddings.
3. Chunks are persisted in SQL and mirrored to Qdrant (if available).
4. Query requests run lexical + vector retrieval and optional graph expansion.
5. The orchestrator composes an answer with confidence score and citations.
6. Brief service turns retrieved evidence into a structured executive brief and markdown export.

## Evaluation flow

1. Benchmark service runs fixed golden retrieval cases.
2. Per-case recall is computed from expected vs retrieved source titles.
3. Recent query logs are scored for citation density and faithfulness heuristics.
4. A combined grade (`A`-`D`) is produced and surfaced in frontend scoreboard.

## Reliability choices

- Qdrant and Neo4j connectors include in-memory fallback so local demos still work.
- Every chat query is logged to `query_logs` for observability and replay.
- API middleware emits request latency/count metrics and request IDs.
- End-to-end tests verify ingestion, retrieval, graph lookup, chat output, brief generation, and benchmark API behavior.
