from __future__ import annotations

from pathlib import Path

from biof_connectors.documents import SourcePayload


SUPPORTED_EXTENSIONS = {".txt", ".md", ".csv", ".pdf", ".docx"}


def _load_pdf(path: Path) -> str:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _load_docx(path: Path) -> str:
    from docx import Document

    doc = Document(str(path))
    return "\n".join(paragraph.text for paragraph in doc.paragraphs)


def load_file_payload(path_str: str, title: str | None = None, metadata: dict | None = None) -> SourcePayload:
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(f"File does not exist: {path}")

    extension = path.suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported extension: {extension}")

    if extension in {".txt", ".md", ".csv"}:
        content = path.read_text(encoding="utf-8", errors="ignore")
    elif extension == ".pdf":
        content = _load_pdf(path)
    else:
        content = _load_docx(path)

    return SourcePayload(
        title=title or path.stem,
        source_type=extension[1:],
        source_uri=str(path.resolve()),
        content=content,
        metadata=metadata or {},
    )
