from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from biof_api.api.deps import require_api_token
from biof_api.db.session import get_db
from biof_api.schemas.retrieval import RetrievalQueryRequest, RetrievalResponse
from biof_api.services.retrieval import RetrievalService

router = APIRouter(prefix="/retrieval", tags=["retrieval"])


@router.post("/query", response_model=RetrievalResponse, dependencies=[Depends(require_api_token)])
def query_retrieval(payload: RetrievalQueryRequest, db: Session = Depends(get_db)) -> RetrievalResponse:
    service = RetrievalService(db)
    return service.query(payload)
