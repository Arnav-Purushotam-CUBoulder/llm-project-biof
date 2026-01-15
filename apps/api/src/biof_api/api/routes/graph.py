from fastapi import APIRouter, Depends

from biof_api.api.deps import require_api_token
from biof_api.schemas.graph import GraphQueryRequest, GraphQueryResponse
from biof_api.services.graph import GraphService

router = APIRouter(prefix="/graph", tags=["graph"])


@router.post("/query", response_model=GraphQueryResponse, dependencies=[Depends(require_api_token)])
def query_graph(payload: GraphQueryRequest) -> GraphQueryResponse:
    service = GraphService()
    return service.query(payload)
