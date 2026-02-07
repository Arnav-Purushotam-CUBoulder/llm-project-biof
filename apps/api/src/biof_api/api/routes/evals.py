from biof_api.api.deps import require_api_token
from biof_api.db.session import get_db
from biof_api.schemas.evals import BenchmarkRunRequest, BenchmarkSummaryResponse
from biof_api.services.evals import EvalService
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

router = APIRouter(prefix="/evals", tags=["evals"])


@router.post(
    "/benchmark",
    response_model=BenchmarkSummaryResponse,
    dependencies=[Depends(require_api_token)],
)
def run_benchmark(
    payload: BenchmarkRunRequest,
    db: Session = Depends(get_db),
) -> BenchmarkSummaryResponse:
    service = EvalService(db)
    return service.benchmark(payload)
