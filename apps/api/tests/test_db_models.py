from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from biof_api.db.base import Base
from biof_api.db.models import SourceDocument


def test_source_document_can_persist_to_sqlite() -> None:
    engine = create_engine("sqlite+pysqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)

    with Session(bind=engine) as session:
        doc = SourceDocument(
            title="Mock Study",
            source_type="pdf",
            source_uri="mock://study",
            content_text="Sample text",
            metadata_json={"topic": "immunology"},
        )
        session.add(doc)
        session.commit()

        saved = session.query(SourceDocument).first()
        assert saved is not None
        assert saved.title == "Mock Study"
