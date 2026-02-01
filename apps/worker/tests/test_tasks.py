from pathlib import Path

from biof_api.db.base import Base
from biof_api.db.session import engine
from biof_worker.tasks import ingest_file_source_task


def test_ingest_file_source_task_returns_document_payload() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    source_path = Path("data/mock/mock_study.md").resolve()
    result = ingest_file_source_task(path=str(source_path), title="Task Study", metadata={"batch": "nightly"})

    assert result["title"] == "Task Study"
    assert result["chunk_count"] >= 1
