from fastapi import APIRouter, Depends

from biof_api.api.deps import require_api_token
from biof_api.schemas.auth import TokenValidationResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/validate", response_model=TokenValidationResponse)
def validate_token(_: str = Depends(require_api_token)) -> TokenValidationResponse:
    return TokenValidationResponse(valid=True, subject="researcher")
