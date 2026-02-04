from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from biof_api.db.models import QueryLog, ResearchSession
from biof_api.schemas.chat import (
    AgentRoute,
    ChatCitation,
    ChatQueryRequest,
    ChatResponse,
)
from biof_api.schemas.graph import GraphQueryRequest
from biof_api.schemas.retrieval import RetrievalQueryRequest
from biof_api.services.graph import GraphService
from biof_api.services.retrieval import RetrievalService
from sqlalchemy.orm import Session


@dataclass(slots=True)
class QueryStats:
    source_count: int
    route: AgentRoute


class AgentOrchestrator:
    """Routes requests to the right tools and assembles grounded answers."""

    def __init__(self, db: Session):
        self.db = db
        self.retrieval = RetrievalService(db)
        self.graph = GraphService()

    def route_query(self, question: str, explicit_mode: AgentRoute | None = None) -> AgentRoute:
        if explicit_mode is not None and explicit_mode != AgentRoute.AUTO:
            return explicit_mode

        lowered = question.lower()
        graph_terms = ["relationship", "pathway", "interacts", "network"]
        analytics_terms = ["trend", "average", "count", "how many", "distribution"]
        blended_terms = ["compare", "evidence", "source", "paper"]

        has_graph = any(token in lowered for token in graph_terms)
        has_blended = any(token in lowered for token in blended_terms)

        if has_graph and has_blended:
            return AgentRoute.BLENDED
        if has_graph:
            return AgentRoute.GRAPH
        if any(token in lowered for token in analytics_terms):
            return AgentRoute.ANALYTICS
        if has_blended:
            return AgentRoute.BLENDED
        return AgentRoute.RETRIEVAL

    def _get_or_create_session(self, session_id: str | None) -> ResearchSession:
        if session_id:
            found = self.db.get(ResearchSession, session_id)
            if found:
                return found

        session = ResearchSession(user_id="researcher", title="Research Session")
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def _analytics_summary(self) -> tuple[str, list[ChatCitation], QueryStats]:
        total_queries = self.db.query(QueryLog).count()
        total_sessions = self.db.query(ResearchSession).count()
        answer = (
            f"Current workspace has {total_sessions} session(s) and {total_queries} logged query result(s). "
            "Use retrieval mode for source-backed deep dives."
        )
        return answer, [], QueryStats(source_count=0, route=AgentRoute.ANALYTICS)

    def run(self, payload: ChatQueryRequest) -> ChatResponse:
        start = perf_counter()
        route = self.route_query(payload.question, explicit_mode=payload.mode)

        if route == AgentRoute.ANALYTICS:
            answer, citations, stats = self._analytics_summary()
        elif route == AgentRoute.GRAPH:
            graph = self.graph.query(GraphQueryRequest(query=payload.question, top_k=payload.top_k))
            citations = [
                ChatCitation(title=hit.title, source_uri=f"graph://{hit.target}", snippet=f"{hit.relation}: {hit.target}")
                for hit in graph.hits
            ]
            answer = (
                "Graph evidence indicates key entities linked to your query: "
                + ", ".join(f"{hit.target} ({hit.relation})" for hit in graph.hits[:4])
            )
            stats = QueryStats(source_count=len(citations), route=route)
        elif route == AgentRoute.BLENDED:
            retrieval = self.retrieval.query(RetrievalQueryRequest(query=payload.question, top_k=payload.top_k))
            graph = self.graph.query(GraphQueryRequest(query=payload.question, top_k=min(payload.top_k, 6)))
            citations = [
                ChatCitation(title=row.title, source_uri=row.source_uri, snippet=row.text[:220])
                for row in retrieval.results
            ]
            citations.extend(
                ChatCitation(title=hit.title, source_uri=f"graph://{hit.target}", snippet=f"{hit.relation}: {hit.target}")
                for hit in graph.hits
            )
            answer = (
                "Blended analysis across retrieved studies and graph signals suggests: "
                + " ".join(row.text[:120] for row in retrieval.results[:2])
            )
            stats = QueryStats(source_count=len(citations), route=route)
        else:
            retrieval = self.retrieval.query(RetrievalQueryRequest(query=payload.question, top_k=payload.top_k))
            citations = [
                ChatCitation(title=row.title, source_uri=row.source_uri, snippet=row.text[:240])
                for row in retrieval.results
            ]
            answer = (
                "Retrieved evidence highlights the following: "
                + " ".join(row.text[:130] for row in retrieval.results[:3])
            )
            stats = QueryStats(source_count=len(citations), route=route)

        elapsed_ms = int((perf_counter() - start) * 1000)
        confidence = round(min(0.98, 0.55 + stats.source_count * 0.06), 2)

        session = self._get_or_create_session(payload.session_id)
        log = QueryLog(
            session_id=session.id,
            question=payload.question,
            answer=answer,
            confidence=confidence,
            citations_json=[citation.model_dump() for citation in citations],
            latency_ms=elapsed_ms,
        )
        self.db.add(log)
        self.db.commit()

        return ChatResponse(
            session_id=session.id,
            answer=answer,
            route=stats.route,
            confidence=confidence,
            citations=citations,
            latency_ms=elapsed_ms,
        )
