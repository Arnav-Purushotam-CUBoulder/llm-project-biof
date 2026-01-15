from __future__ import annotations

from biof_api.schemas.graph import GraphHitResponse, GraphQueryRequest, GraphQueryResponse
from biof_api.services.graph_index import get_graph_store


class GraphService:
    def __init__(self) -> None:
        self.store = get_graph_store()

    def query(self, payload: GraphQueryRequest) -> GraphQueryResponse:
        hits = self.store.query(query=payload.query, limit=payload.top_k)
        return GraphQueryResponse(
            query=payload.query,
            hits=[
                GraphHitResponse(
                    document_id=hit.document_id,
                    title=hit.title,
                    relation=hit.relation,
                    target=hit.target,
                    score=hit.score,
                )
                for hit in hits
            ],
        )
