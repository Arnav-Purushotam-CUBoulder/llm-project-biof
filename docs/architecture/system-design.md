# System Architecture

## High-level components

```mermaid
graph TD
    U[Researcher UI\nNext.js Frontend] -->|REST + SSE| API[FastAPI Backend]
    API --> ORCH[Agent Orchestrator\nIntent Router]
    ORCH --> RET[Hybrid Retrieval]
    ORCH --> GRA[Graph Query Service]
    ORCH --> ANA[Analytics Service]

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
    EVAL[Evaluation Suite] --> API
```

## Retrieval flow

1. Source ingestion parses input documents (`txt`, `md`, `csv`, `pdf`, `docx`, web pages).
2. Content is chunked and embedded with deterministic local embeddings.
3. Chunks are persisted in SQL and mirrored to Qdrant (if available).
4. Query requests run lexical + vector retrieval and optional graph expansion.
5. The orchestrator composes an answer with confidence score and citations.

## Reliability choices

- Qdrant and Neo4j connectors include in-memory fallback so local demos still work.
- Every chat query is logged to `query_logs` for observability and replay.
- API middleware emits request latency/count metrics and request IDs.
- End-to-end tests verify ingestion, retrieval, graph lookup, and chat output.
