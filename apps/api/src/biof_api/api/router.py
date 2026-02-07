from biof_api.api.routes import (
    auth,
    brief,
    chat,
    evals,
    graph,
    health,
    metrics,
    retrieval,
    sources,
)
from fastapi import APIRouter

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(sources.router)
api_router.include_router(retrieval.router)
api_router.include_router(graph.router)
api_router.include_router(chat.router)
api_router.include_router(metrics.router)
api_router.include_router(brief.router)
api_router.include_router(evals.router)
