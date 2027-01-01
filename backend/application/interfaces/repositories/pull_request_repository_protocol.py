from typing import Protocol

from infrastructure.db.models import PullRequest, PullRequestReview


class PullRequestRepositoryProtocol(Protocol):
    async def get_by_repository_and_number(self, repository_id: int, number: int) -> PullRequest | None:
        ...

    async def get_by_github_ids(self, github_ids: list[int]) -> list[PullRequest]:
        ...

    async def list_by_repository_id(self, repository_id: int) -> list[PullRequest]:
        ...

    async def add_many(self, pull_requests: list[PullRequest]) -> None:
        ...

    async def list_reviews_by_pull_request_id(self, pull_request_id: int) -> list[PullRequestReview]:
        ...

    async def add_reviews(self, reviews: list[PullRequestReview]) -> None:
        ...

    async def delete_review(self, review: PullRequestReview) -> None:
        ...
