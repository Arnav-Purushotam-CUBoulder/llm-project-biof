from __future__ import annotations

from biof_api.db.models import DocumentChunk, SourceDocument
from sqlalchemy.orm import Session

from biof_connectors.chunking import chunk_text
from biof_connectors.documents import SourcePayload


class IngestionRepository:
    """Store source content and precomputed chunks in SQL."""

    def __init__(self, db: Session):
        self.db = db

    def save_source(self, payload: SourcePayload) -> SourceDocument:
        document = SourceDocument(
            title=payload.title,
            source_type=payload.source_type,
            source_uri=payload.source_uri,
            content_text=payload.content,
            metadata_json=payload.metadata,
        )

        for chunk in chunk_text(payload.content):
            document.chunks.append(
                DocumentChunk(
                    chunk_index=chunk.chunk_index,
                    chunk_text=chunk.text,
                    token_count=chunk.token_count,
                    embedding=chunk.embedding,
                )
            )

        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)
        return document

    def list_sources(self, limit: int = 100) -> list[SourceDocument]:
        return (
            self.db.query(SourceDocument)
            .order_by(SourceDocument.created_at.desc())
            .limit(limit)
            .all()
        )
