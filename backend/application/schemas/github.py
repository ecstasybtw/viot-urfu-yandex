from typing import Literal

from pydantic import BaseModel, Field, SecretStr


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
