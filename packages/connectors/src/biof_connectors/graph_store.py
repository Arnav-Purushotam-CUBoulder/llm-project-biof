from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from neo4j import GraphDatabase


@dataclass(slots=True)
class GraphHit:
    document_id: str
    title: str
    relation: str
    target: str
    score: float


class InMemoryGraphStore:
    def __init__(self) -> None:
        self.relations: list[dict] = []

    def upsert_document(self, document_id: str, title: str, metadata: dict, content: str) -> None:
        for relation in extract_relations(content):
            self.relations.append(
                {
                    "document_id": document_id,
                    "title": title,
                    "relation": relation[0],
                    "target": relation[1],
                    "metadata": metadata,
                    "created_at": datetime.now(UTC).isoformat(),
                }
            )

    def query(self, query: str, limit: int = 8) -> list[GraphHit]:
        lowered = query.lower()
        matches = [row for row in self.relations if lowered in row["target"].lower()]
        if not matches:
            matches = self.relations

        return [
            GraphHit(
                document_id=row["document_id"],
                title=row["title"],
                relation=row["relation"],
                target=row["target"],
                score=0.78,
            )
            for row in matches[:limit]
        ]


def extract_relations(content: str) -> list[tuple[str, str]]:
    keywords = {
        "glioblastoma": "Disease",
        "interferon": "Pathway",
        "crispr": "Method",
        "temozolomide": "Drug",
        "immunology": "Domain",
    }

    found: list[tuple[str, str]] = []
    text = content.lower()
    for key, relation in keywords.items():
        if key in text:
            found.append((relation, key))

    if not found:
        found.append(("Topic", "general biology"))
    return found


class Neo4jGraphStore:
    """Graph store that writes to Neo4j when available and falls back in-memory."""

    def __init__(self, uri: str, user: str, password: str) -> None:
        self.fallback = InMemoryGraphStore()
        self.driver = None

        try:
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
            self.driver.verify_connectivity()
        except Exception:
            self.driver = None

    def upsert_document(self, document_id: str, title: str, metadata: dict, content: str) -> None:
        self.fallback.upsert_document(
            document_id=document_id,
            title=title,
            metadata=metadata,
            content=content,
        )

        if self.driver is None:
            return

        relations = extract_relations(content)
        statement = """
        MERGE (d:Document {id: $document_id})
        SET d.title = $title, d.metadata = $metadata
        WITH d
        UNWIND $relations AS rel
        MERGE (e:Entity {name: rel.target})
        SET e.kind = rel.kind
        MERGE (d)-[:MENTIONS]->(e)
        """

        payload = [{"kind": relation, "target": target} for relation, target in relations]
        with self.driver.session() as session:
            session.run(
                statement,
                document_id=document_id,
                title=title,
                metadata=metadata,
                relations=payload,
            )

    def query(self, query: str, limit: int = 8) -> list[GraphHit]:
        if self.driver is None:
            return self.fallback.query(query=query, limit=limit)

        statement = """
        MATCH (d:Document)-[:MENTIONS]->(e:Entity)
        WHERE toLower(e.name) CONTAINS toLower($entity_query)
        RETURN d.id AS document_id, d.title AS title, e.kind AS relation, e.name AS target
        LIMIT $limit
        """
        with self.driver.session() as session:
            records = session.run(statement, entity_query=query, limit=limit).data()

        if not records:
            return self.fallback.query(query=query, limit=limit)

        return [
            GraphHit(
                document_id=str(record["document_id"]),
                title=str(record["title"]),
                relation=str(record["relation"]),
                target=str(record["target"]),
                score=0.84,
            )
            for record in records
        ]
