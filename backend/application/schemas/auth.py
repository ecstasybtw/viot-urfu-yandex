from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class TokenType(StrEnum):
    ACCESS = 'access'
    REFRESH = 'refresh'


class TokenPair(BaseModel):
    access_token: str = Field(min_length=1, repr=False)
    refresh_token: str = Field(min_length=1, repr=False)
    token_type: Literal['Bearer'] = 'Bearer'


class TokenClaims(BaseModel):
    sub: str = Field(pattern=r'^[1-9][0-9]*$')
    type: TokenType
    iat: int
    exp: int
    jti: str = Field(min_length=1)

class AccessTokenResponse(BaseModel):
    access_token: str = Field(min_length=1, repr=False)
    token_type: Literal['Bearer'] = 'Bearer'

class CurrentUser(BaseModel):
    github_id: int
    login: str
