from typing import Protocol

from pydantic import SecretStr

from application.schemas.github import GitHubTokenResponse, GitHubUserResponse


class GitHubClientProtocol(Protocol):
    def build_authorization_url(self, state: str) -> str:
        ...

    async def exchange_code(
        self, code: str, *, code_verifier: str | None = None
    ) -> GitHubTokenResponse:
        ...

    async def get_user(self, access_token: SecretStr) -> GitHubUserResponse:
        ...
