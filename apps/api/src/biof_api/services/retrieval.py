from __future__ import annotations

from sqlalchemy.orm import Session

from biof_agent.retrieval import HybridRetriever
from biof_api.schemas.retrieval import RetrievalQueryRequest, RetrievalResponse, RetrievalResult
from biof_api.services.vector_index import get_vector_index


class RetrievalService:
    def __init__(self, db: Session):
        self.db = db
        self.retriever = HybridRetriever(db)
        self.vector_index = get_vector_index()

    def query(self, payload: RetrievalQueryRequest) -> RetrievalResponse:
        external_results = self.vector_index.search(query=payload.query, limit=payload.top_k)
        merged = self.retriever.search(query=payload.query, external_results=external_results, limit=payload.top_k)

        return RetrievalResponse(
            query=payload.query,
            results=[
                RetrievalResult(
                    chunk_id=row.chunk_id,
                    document_id=row.document_id,
                    title=row.title,
                    text=row.text,
                    score=row.score,
                    source_uri=row.source_uri,
                    metadata=row.metadata,
                )
                for row in merged
            ],
        )
