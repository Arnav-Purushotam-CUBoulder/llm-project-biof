from __future__ import annotations

from sqlalchemy.orm import Session

from biof_agent.orchestrator import AgentOrchestrator
from biof_api.db.models import ResearchSession
from biof_api.schemas.chat import ChatQueryRequest, ChatResponse, SessionListResponse, SessionSummary


class ChatService:
    def __init__(self, db: Session):
        self.db = db
        self.orchestrator = AgentOrchestrator(db)

    def query(self, payload: ChatQueryRequest) -> ChatResponse:
        return self.orchestrator.run(payload)

    def list_sessions(self) -> SessionListResponse:
        sessions = self.db.query(ResearchSession).order_by(ResearchSession.created_at.desc()).limit(50).all()
        items = [
            SessionSummary(id=session.id, title=session.title, query_count=len(session.queries))
            for session in sessions
        ]
        return SessionListResponse(items=items)
