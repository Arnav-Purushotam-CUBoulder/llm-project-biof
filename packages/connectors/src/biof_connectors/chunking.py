from __future__ import annotations

from biof_connectors.documents import ChunkPayload


def naive_embedding(text: str, dims: int = 8) -> list[float]:
    """Deterministic toy embedding for local/demo mode."""

    bucket = [0.0] * dims
    for idx, char in enumerate(text.encode("utf-8")):
        bucket[idx % dims] += (char % 19) / 19.0

    total = sum(bucket) or 1.0
    return [round(value / total, 6) for value in bucket]


def chunk_text(content: str, chunk_size: int = 450, overlap: int = 60) -> list[ChunkPayload]:
    """Split text into overlapping chunks."""

    cleaned = " ".join(content.split())
    if not cleaned:
        return []

    chunks: list[ChunkPayload] = []
    start = 0
    index = 0
    while start < len(cleaned):
        end = start + chunk_size
        snippet = cleaned[start:end]
        chunks.append(
            ChunkPayload(
                chunk_index=index,
                text=snippet,
                token_count=max(1, len(snippet.split())),
                embedding=naive_embedding(snippet),
            )
        )
        if end >= len(cleaned):
            break
        start = max(0, end - overlap)
        index += 1

    return chunks
