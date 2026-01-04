from fastapi import APIRouter, Depends

from biof_api.api.deps import get_app_settings
from biof_api.core.config import Settings
from biof_api.schemas.common import HealthResponse

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
def health_check(settings: Settings = Depends(get_app_settings)) -> HealthResponse:
    return HealthResponse(environment=settings.app_env, service=settings.app_name)
