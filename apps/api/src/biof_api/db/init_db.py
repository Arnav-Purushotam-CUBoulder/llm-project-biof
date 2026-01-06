from sqlalchemy.orm import Session

from biof_api.db.base import Base
from biof_api.db.models import DocumentChunk, QueryLog, ResearchSession, SourceDocument
from biof_api.db.session import engine


def initialize_database() -> None:
    """Create tables for local development fallback."""

    Base.metadata.create_all(bind=engine)


def seed_demo_data(db: Session) -> None:
    """Seed tiny data set if empty for local demos."""

    doc_exists = db.query(SourceDocument).first()
    if doc_exists:
        return

    document = SourceDocument(
        title="Mock CRISPR Review 2025",
        source_type="pdf",
        source_uri="mock://crispr-review-2025",
        content_text=(
            "CRISPR screening in glioblastoma models reveals immune signaling pathways "
            "that influence temozolomide resistance."
        ),
        metadata_json={"domain": "oncology", "year": 2025},
    )

    chunk = DocumentChunk(
        chunk_index=0,
        chunk_text=document.content_text,
        token_count=23,
        embedding=[0.12, 0.22, 0.84],
    )
    document.chunks.append(chunk)

    session = ResearchSession(user_id="demo-user", title="Initial Research Session")
    query = QueryLog(
        question="What influences temozolomide resistance?",
        answer="Immune signaling pathways identified by CRISPR screening.",
        confidence=0.81,
        citations_json=[{"title": document.title, "uri": document.source_uri}],
        latency_ms=420,
    )
    session.queries.append(query)

    db.add(document)
    db.add(session)
    db.commit()
