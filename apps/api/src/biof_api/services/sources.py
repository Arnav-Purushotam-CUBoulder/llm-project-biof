from __future__ import annotations

from sqlalchemy.orm import Session

from biof_connectors.loaders.file_loader import load_file_payload
from biof_connectors.loaders.web_loader import load_web_payload
from biof_connectors.repository import IngestionRepository

from biof_api.schemas.sources import IngestFileRequest, IngestWebRequest, SourceResponse
from biof_api.services.graph_index import get_graph_store
from biof_api.services.vector_index import get_vector_index


class SourceService:
    def __init__(self, db: Session):
        self.repo = IngestionRepository(db)
        self.vector_index = get_vector_index()
        self.graph_store = get_graph_store()

    def _index_document(self, doc_id: str) -> None:
        docs = self.repo.list_sources(limit=200)
        selected = next((doc for doc in docs if doc.id == doc_id), None)
        if selected is None:
            return

        rows = [
            {
                "chunk_id": chunk.id,
                "document_id": selected.id,
                "text": chunk.chunk_text,
                "embedding": chunk.embedding,
                "metadata": selected.metadata_json or {},
            }
            for chunk in selected.chunks
        ]
        self.vector_index.upsert(rows)
        self.graph_store.upsert_document(
            document_id=selected.id,
            title=selected.title,
            metadata=selected.metadata_json or {},
            content=selected.content_text,
        )

    def ingest_file(self, request: IngestFileRequest) -> SourceResponse:
        payload = load_file_payload(path_str=request.path, title=request.title, metadata=request.metadata)
        doc = self.repo.save_source(payload)
        self._index_document(doc_id=doc.id)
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
        self._index_document(doc_id=doc.id)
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
