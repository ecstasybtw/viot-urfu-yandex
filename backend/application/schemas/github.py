from typing import Literal

from pydantic import AwareDatetime, BaseModel, Field, SecretStr


class GitHubTokenResponse(BaseModel):
    access_token: SecretStr = Field(min_length=1)
    token_type: Literal['bearer']
    scope: str
    expires_in: int | None = Field(default=None, gt=0)
    refresh_token: SecretStr | None = Field(default=None, min_length=1)
    refresh_token_expires_in: int | None = Field(default=None, gt=0)


class GitHubUserResponse(BaseModel):
    id: int = Field(gt=0)
    login: str = Field(min_length=1)
    avatar_url: str = Field(min_length=1)
    name: str | None = None


class GitHubActorResponse(BaseModel):
    id: int = Field(gt=0)
    login: str = Field(min_length=1)


class GitHubRepositoryResponse(BaseModel):
    id: int = Field(gt=0)
    owner: GitHubActorResponse
    name: str = Field(min_length=1)
    full_name: str = Field(min_length=1)
    description: str | None
    html_url: str = Field(min_length=1)
    private: bool
    archived: bool
    default_branch: str = Field(min_length=1)
    stargazers_count: int = Field(ge=0)
    forks_count: int = Field(ge=0)
    created_at: AwareDatetime
    updated_at: AwareDatetime


class GitHubPullRequestResponse(BaseModel):
    id: int = Field(gt=0)
    number: int = Field(gt=0)
    title: str
    html_url: str = Field(min_length=1)
    user: GitHubActorResponse | None
    state: Literal['open', 'closed']
    draft: bool
    created_at: AwareDatetime
    updated_at: AwareDatetime
    closed_at: AwareDatetime | None = None
    merged_at: AwareDatetime | None = None


class GitHubReviewResponse(BaseModel):
    id: int = Field(gt=0)
    user: GitHubActorResponse | None
    state: Literal['APPROVED', 'CHANGES_REQUESTED', 'COMMENTED', 'DISMISSED', 'PENDING']
    html_url: str = Field(min_length=1)
    submitted_at: AwareDatetime | None = None


class GitHubIssuePullRequestReference(BaseModel):
    url: str = Field(min_length=1)


class GitHubIssueResponse(BaseModel):
    id: int = Field(gt=0)
    number: int = Field(gt=0)
    title: str
    html_url: str = Field(min_length=1)
    user: GitHubActorResponse | None
    state: Literal['open', 'closed']
    comments: int = Field(ge=0)
    created_at: AwareDatetime
    updated_at: AwareDatetime
    closed_at: AwareDatetime | None = None
    pull_request: GitHubIssuePullRequestReference | None = None
