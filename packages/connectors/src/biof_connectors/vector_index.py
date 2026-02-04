from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from biof_connectors.chunking import naive_embedding


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: str
    document_id: str
    text: str
    score: float
    metadata: dict


class InMemoryVectorIndex:
    """Fallback vector index used when Qdrant is not available."""

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def upsert(self, rows: list[dict]) -> None:
        self.rows.extend(rows)

    def search(self, query: str, limit: int = 6) -> list[RetrievedChunk]:
        query_embedding = naive_embedding(query)
        scored = []
        for row in self.rows:
            score = cosine_similarity(query_embedding, row["embedding"])
            scored.append((score, row))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            RetrievedChunk(
                chunk_id=item["chunk_id"],
                document_id=item["document_id"],
                text=item["text"],
                score=score,
                metadata=item.get("metadata", {}),
            )
            for score, item in scored[:limit]
        ]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    numerator = sum(x * y for x, y in zip(a, b, strict=False))
    denom_a = sqrt(sum(x * x for x in a))
    denom_b = sqrt(sum(y * y for y in b))
    if denom_a == 0 or denom_b == 0:
        return 0.0
    return numerator / (denom_a * denom_b)


class QdrantHybridIndex:
    """Hybrid vector index with graceful fallback when Qdrant is unavailable."""

    def __init__(self, url: str, collection: str = "biof_chunks", dims: int = 8) -> None:
        self.collection = collection
        self.dims = dims
        self.fallback = InMemoryVectorIndex()
        self.client: QdrantClient | None = None

        try:
            self.client = QdrantClient(url=url, timeout=2)
            self._ensure_collection()
        except Exception:
            self.client = None

    def _ensure_collection(self) -> None:
        assert self.client is not None
        collections = self.client.get_collections().collections
        if any(collection.name == self.collection for collection in collections):
            return

        self.client.create_collection(
            collection_name=self.collection,
            vectors_config=qmodels.VectorParams(size=self.dims, distance=qmodels.Distance.COSINE),
        )

    def upsert(self, rows: list[dict]) -> None:
        self.fallback.upsert(rows)
        if self.client is None or not rows:
            return

        points = [
            qmodels.PointStruct(
                id=row["chunk_id"],
                vector=row["embedding"],
                payload={
                    "document_id": row["document_id"],
                    "text": row["text"],
                    "metadata": row.get("metadata", {}),
                },
            )
            for row in rows
        ]

        self.client.upsert(collection_name=self.collection, points=points, wait=True)

    def search(self, query: str, limit: int = 6) -> list[RetrievedChunk]:
        query_embedding = naive_embedding(query)

        if self.client is None:
            return self.fallback.search(query, limit)

        try:
            result = self.client.query_points(
                collection_name=self.collection,
                query=query_embedding,
                limit=limit,
            )
            points = getattr(result, "points", [])
            return [
                RetrievedChunk(
                    chunk_id=str(point.id),
                    document_id=str((point.payload or {}).get("document_id", "")),
                    text=str((point.payload or {}).get("text", "")),
                    score=float(point.score or 0.0),
                    metadata=dict((point.payload or {}).get("metadata", {})),
                )
                for point in points
            ]
        except Exception:
            return self.fallback.search(query, limit)
