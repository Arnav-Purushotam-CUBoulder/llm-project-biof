from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials

from biof_api.core.config import Settings, get_settings
from biof_api.core.security import bearer_scheme, validate_bearer_token


def get_app_settings() -> Settings:
    return get_settings()


def require_api_token(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    settings: Settings = Depends(get_app_settings),
) -> str:
    return validate_bearer_token(creds=creds, settings=settings)
