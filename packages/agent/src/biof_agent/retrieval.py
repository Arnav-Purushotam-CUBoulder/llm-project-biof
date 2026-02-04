from __future__ import annotations

from dataclasses import dataclass

from biof_api.db.models import DocumentChunk, SourceDocument
from biof_connectors.chunking import naive_embedding
from biof_connectors.vector_index import RetrievedChunk
from sqlalchemy.orm import Session


@dataclass(slots=True)
class HybridSearchResult:
    chunk_id: str
    document_id: str
    title: str
    text: str
    score: float
    source_uri: str
    metadata: dict


def lexical_overlap_score(query: str, text: str) -> float:
    query_terms = {token.lower() for token in query.split() if token.strip()}
    text_terms = {token.lower() for token in text.split() if token.strip()}
    if not query_terms or not text_terms:
        return 0.0
    overlap = len(query_terms.intersection(text_terms))
    return overlap / len(query_terms)


def cosine_similarity(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    norm_a = sum(x * x for x in a) ** 0.5
    norm_b = sum(y * y for y in b) ** 0.5
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(dot / (norm_a * norm_b))


class HybridRetriever:
    """Hybrid retriever over SQL chunks plus optional external vector index."""

    def __init__(self, db: Session):
        self.db = db

    def _sql_candidates(
        self,
        query: str,
        limit: int = 20,
    ) -> list[tuple[DocumentChunk, SourceDocument, float]]:
        rows = self.db.query(DocumentChunk, SourceDocument).join(SourceDocument).limit(limit).all()
        query_embedding = naive_embedding(query)

        scored: list[tuple[DocumentChunk, SourceDocument, float]] = []
        for chunk, document in rows:
            lexical = lexical_overlap_score(query=query, text=chunk.chunk_text)
            embedding = [float(value) for value in (chunk.embedding or [])]
            semantic = cosine_similarity(query_embedding, embedding)
            score = 0.6 * semantic + 0.4 * lexical
            scored.append((chunk, document, score))

        scored.sort(key=lambda item: item[2], reverse=True)
        return scored

    def search(
        self,
        query: str,
        external_results: list[RetrievedChunk] | None = None,
        limit: int = 6,
    ) -> list[HybridSearchResult]:
        candidates = self._sql_candidates(query=query, limit=80)

        external_map = {result.chunk_id: result for result in (external_results or [])}
        merged: list[HybridSearchResult] = []

        for chunk, document, score in candidates:
            retrieved = external_map.get(chunk.id)
            external_boost = retrieved.score if retrieved else 0.0
            final_score = 0.75 * score + 0.25 * external_boost
            merged.append(
                HybridSearchResult(
                    chunk_id=chunk.id,
                    document_id=document.id,
                    title=document.title,
                    text=chunk.chunk_text,
                    score=round(final_score, 4),
                    source_uri=document.source_uri,
                    metadata=document.metadata_json or {},
                )
            )

        merged.sort(key=lambda item: item.score, reverse=True)
        return merged[:limit]
