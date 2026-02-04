from __future__ import annotations

import httpx
from biof_connectors.documents import SourcePayload
from bs4 import BeautifulSoup


def load_web_payload(url: str, title: str | None = None, metadata: dict | None = None) -> SourcePayload:
    with httpx.Client(timeout=20.0, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    page_title = title or (soup.title.string.strip() if soup.title and soup.title.string else url)

    for script in soup(["script", "style"]):
        script.decompose()

    content = "\n".join(line.strip() for line in soup.get_text("\n").splitlines() if line.strip())

    return SourcePayload(
        title=page_title,
        source_type="web",
        source_uri=url,
        content=content,
        metadata=metadata or {},
    )
