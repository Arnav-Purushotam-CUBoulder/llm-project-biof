from __future__ import annotations

from sqlalchemy.orm import Session

from biof_connectors.loaders.file_loader import load_file_payload
from biof_connectors.loaders.web_loader import load_web_payload
from biof_connectors.repository import IngestionRepository

from biof_api.schemas.sources import IngestFileRequest, IngestWebRequest, SourceResponse


class SourceService:
    def __init__(self, db: Session):
        self.repo = IngestionRepository(db)

    def ingest_file(self, request: IngestFileRequest) -> SourceResponse:
        payload = load_file_payload(path_str=request.path, title=request.title, metadata=request.metadata)
        doc = self.repo.save_source(payload)
        return SourceResponse(
            id=doc.id,
            title=doc.title,
            source_type=doc.source_type,
            source_uri=doc.source_uri,
            chunk_count=len(doc.chunks),
            created_at=doc.created_at,
        )

    def ingest_web(self, request: IngestWebRequest) -> SourceResponse:
        payload = load_web_payload(url=request.url, title=request.title, metadata=request.metadata)
        doc = self.repo.save_source(payload)
        return SourceResponse(
            id=doc.id,
            title=doc.title,
            source_type=doc.source_type,
            source_uri=doc.source_uri,
            chunk_count=len(doc.chunks),
            created_at=doc.created_at,
        )

    def list_sources(self) -> list[SourceResponse]:
        docs = self.repo.list_sources()
        return [
            SourceResponse(
                id=doc.id,
                title=doc.title,
                source_type=doc.source_type,
                source_uri=doc.source_uri,
                chunk_count=len(doc.chunks),
                created_at=doc.created_at,
            )
            for doc in docs
        ]
