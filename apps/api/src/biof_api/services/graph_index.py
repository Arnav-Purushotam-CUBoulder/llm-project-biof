from functools import lru_cache

from biof_api.core.config import get_settings
from biof_connectors.graph_store import Neo4jGraphStore


@lru_cache
def get_graph_store() -> Neo4jGraphStore:
    settings = get_settings()
    return Neo4jGraphStore(
        uri=settings.neo4j_uri,
        user=settings.neo4j_user,
        password=settings.neo4j_password,
    )
