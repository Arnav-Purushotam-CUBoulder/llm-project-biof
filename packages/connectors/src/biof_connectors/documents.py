from dataclasses import dataclass, field


@dataclass(slots=True)
class SourcePayload:
    title: str
    source_type: str
    source_uri: str
    content: str
    metadata: dict = field(default_factory=dict)


@dataclass(slots=True)
class ChunkPayload:
    chunk_index: int
    text: str
    token_count: int
    embedding: list[float]
