from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from biof_api.api.deps import require_api_token
from biof_api.db.session import get_db
from biof_api.schemas.sources import (
    IngestFileRequest,
    IngestWebRequest,
    SourceListResponse,
    SourceResponse,
)
from biof_api.services.sources import SourceService

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("", response_model=SourceListResponse, dependencies=[Depends(require_api_token)])
def list_sources(db: Session = Depends(get_db)) -> SourceListResponse:
    service = SourceService(db)
    return SourceListResponse(items=service.list_sources())


@router.post("/ingest/file", response_model=SourceResponse, dependencies=[Depends(require_api_token)])
def ingest_file(payload: IngestFileRequest, db: Session = Depends(get_db)) -> SourceResponse:
    service = SourceService(db)
    return service.ingest_file(payload)


@router.post("/ingest/web", response_model=SourceResponse, dependencies=[Depends(require_api_token)])
def ingest_web(payload: IngestWebRequest, db: Session = Depends(get_db)) -> SourceResponse:
    service = SourceService(db)
    return service.ingest_web(payload)
