from fastapi import APIRouter, Response

from biof_api.observability.metrics import metrics_payload

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("")
def read_metrics() -> Response:
    payload, content_type = metrics_payload()
    return Response(content=payload, media_type=content_type)
