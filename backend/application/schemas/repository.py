from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RepositoryTrackingCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    owner: str = Field(min_length=1)
    repo: str = Field(min_length=1)


class RepositoryTrackingUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')

    alias: str | None = Field(default=None, min_length=1)
    note: str | None = Field(default=None, min_length=1)


class RepositoryTrackingResponse(BaseModel):
    repository_id: int = Field(gt=0)
    owner: str = Field(min_length=1)
    repo: str = Field(min_length=1)
    html_url: str = Field(min_length=1)
    created_at: datetime
    last_synced_at: datetime | None
    alias: str | None = None
    note: str | None = None
