from __future__ import annotations

from biof_api.db.session import SessionLocal
from biof_api.schemas.sources import IngestFileRequest
from biof_api.services.sources import SourceService
from celery import shared_task


@shared_task(name="biof.ingest_file_source")
def ingest_file_source_task(path: str, title: str, metadata: dict | None = None) -> dict:
    db = SessionLocal()
    try:
        service = SourceService(db)
        response = service.ingest_file(
            IngestFileRequest(path=path, title=title, metadata=metadata or {})
        )
        return response.model_dump()
    finally:
        db.close()
