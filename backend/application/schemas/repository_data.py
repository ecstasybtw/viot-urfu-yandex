from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RepositoryItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    github_id: int = Field(gt=0)
    repository_id: int = Field(gt=0)
    number: int = Field(gt=0)
    title: str
    html_url: str
    author_id: int | None
    author_login: str | None
    state: Literal['open', 'closed']
    created_at: datetime
    updated_at: datetime
    closed_at: datetime | None


class PullRequestResponse(RepositoryItemResponse):
    is_draft: bool
    merged_at: datetime | None


class IssueResponse(RepositoryItemResponse):
    comments_count: int = Field(ge=0)


class PullRequestReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    github_id: int = Field(gt=0)
    pull_request_id: int = Field(gt=0)
    author_id: int | None
    author_login: str | None
    state: Literal['APPROVED', 'CHANGES_REQUESTED', 'COMMENTED', 'DISMISSED', 'PENDING']
    html_url: str
    submitted_at: datetime | None
