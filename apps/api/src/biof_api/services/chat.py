from __future__ import annotations

import json
from collections.abc import Iterator

from biof_agent.orchestrator import AgentOrchestrator
from biof_api.db.models import ResearchSession
from biof_api.schemas.chat import (
    ChatQueryRequest,
    ChatResponse,
    SessionListResponse,
    SessionSummary,
)
from sqlalchemy.orm import Session


class ChatService:
    def __init__(self, db: Session):
        self.db = db
        self.orchestrator = AgentOrchestrator(db)

    def query(self, payload: ChatQueryRequest) -> ChatResponse:
        return self.orchestrator.run(payload)

    def stream(self, payload: ChatQueryRequest) -> Iterator[str]:
        response = self.query(payload)

        for token in response.answer.split():
            chunk = {"type": "token", "value": token}
            yield f"data: {json.dumps(chunk)}\n\n"

        final_chunk = {
            "type": "final",
            "session_id": response.session_id,
            "answer": response.answer,
            "route": response.route.value,
            "confidence": response.confidence,
            "latency_ms": response.latency_ms,
            "citations": [citation.model_dump() for citation in response.citations],
        }
        yield f"data: {json.dumps(final_chunk)}\n\n"

    def list_sessions(self) -> SessionListResponse:
        sessions = self.db.query(ResearchSession).order_by(ResearchSession.created_at.desc()).limit(50).all()
        items = [
            SessionSummary(id=session.id, title=session.title, query_count=len(session.queries))
            for session in sessions
        ]
        return SessionListResponse(items=items)
