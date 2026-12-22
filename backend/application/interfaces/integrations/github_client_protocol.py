from typing import Protocol

from pydantic import SecretStr

from application.schemas.github import (
    GitHubIssueResponse,
    GitHubPullRequestResponse,
    GitHubRepositoryResponse,
    GitHubReviewResponse,
    GitHubTokenResponse,
    GitHubUserResponse,
)


class GitHubClientProtocol(Protocol):
    def build_authorization_url(self, state: str) -> str:
        ...

    async def exchange_code(
        self, code: str, *, code_verifier: str | None = None
    ) -> GitHubTokenResponse:
        ...

    async def get_user(self, access_token: SecretStr) -> GitHubUserResponse:
        ...

    async def get_repository(
        self, owner: str, repo: str, *, access_token: SecretStr | None = None,
    ) -> GitHubRepositoryResponse:
        ...

    async def get_pull_requests(
        self, owner: str, repo: str, *, access_token: SecretStr | None = None,
    ) -> list[GitHubPullRequestResponse]:
        ...

    async def get_pull_request_reviews(
        self, owner: str, repo: str, pull_number: int, *,
        access_token: SecretStr | None = None,
    ) -> list[GitHubReviewResponse]:
        ...

    async def get_issues(
        self, owner: str, repo: str, *, access_token: SecretStr | None = None,
    ) -> list[GitHubIssueResponse]:
        ...
