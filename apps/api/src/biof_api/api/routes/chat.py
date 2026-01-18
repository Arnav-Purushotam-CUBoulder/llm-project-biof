from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from biof_api.api.deps import require_api_token
from biof_api.db.session import get_db
from biof_api.schemas.chat import ChatQueryRequest, ChatResponse, SessionListResponse
from biof_api.services.chat import ChatService

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/query", response_model=ChatResponse, dependencies=[Depends(require_api_token)])
def query_chat(payload: ChatQueryRequest, db: Session = Depends(get_db)) -> ChatResponse:
    service = ChatService(db)
    return service.query(payload)


@router.get("/sessions", response_model=SessionListResponse, dependencies=[Depends(require_api_token)])
def list_sessions(db: Session = Depends(get_db)) -> SessionListResponse:
    service = ChatService(db)
    return service.list_sessions()
