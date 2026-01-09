from datetime import datetime

from pydantic import BaseModel, Field


class IngestFileRequest(BaseModel):
    path: str
    title: str | None = None
    metadata: dict = Field(default_factory=dict)


class IngestWebRequest(BaseModel):
    url: str
    title: str | None = None
    metadata: dict = Field(default_factory=dict)


class SourceResponse(BaseModel):
    id: str
    title: str
    source_type: str
    source_uri: str
    chunk_count: int
    created_at: datetime


class SourceListResponse(BaseModel):
    items: list[SourceResponse]
