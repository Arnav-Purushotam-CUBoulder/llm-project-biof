from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from biof_api.api.router import api_router
from biof_api.core.config import get_settings
from biof_api.db.init_db import initialize_database


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="Biomedical research agent API",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(settings.frontend_url)],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    def _startup() -> None:
        initialize_database()

    app.include_router(api_router)

    return app


app = create_app()
