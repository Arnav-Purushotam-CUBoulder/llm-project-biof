from functools import lru_cache

from biof_api.core.config import get_settings
from biof_connectors.vector_index import QdrantHybridIndex


@lru_cache
def get_vector_index() -> QdrantHybridIndex:
    settings = get_settings()
    return QdrantHybridIndex(url=settings.qdrant_url)
