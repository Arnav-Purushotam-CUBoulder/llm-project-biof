from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from biof_api.core.config import Settings

bearer_scheme = HTTPBearer(auto_error=False)


def validate_bearer_token(
    creds: HTTPAuthorizationCredentials | None,
    settings: Settings,
) -> str:
    """Validate API token for private routes."""

    if creds is None or creds.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")

    if creds.credentials != settings.api_bearer_token:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid bearer token")

    return creds.credentials
