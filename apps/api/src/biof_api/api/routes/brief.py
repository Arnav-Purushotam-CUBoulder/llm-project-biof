from biof_api.api.deps import require_api_token
from biof_api.db.session import get_db
from biof_api.schemas.brief import BriefGenerateRequest, ResearchBriefResponse
from biof_api.services.brief import ResearchBriefService
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

router = APIRouter(prefix="/brief", tags=["brief"])


@router.post(
    "/generate",
    response_model=ResearchBriefResponse,
    dependencies=[Depends(require_api_token)],
)
def generate_brief(
    payload: BriefGenerateRequest,
    db: Session = Depends(get_db),
) -> ResearchBriefResponse:
    service = ResearchBriefService(db)
    return service.generate(payload)
