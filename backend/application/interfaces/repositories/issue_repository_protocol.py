from typing import Protocol

from infrastructure.db.models import Issue


class IssueRepositoryProtocol(Protocol):
    async def get_by_repository_and_number(self, repository_id: int, number: int) -> Issue | None:
        ...

    async def get_by_github_ids(self, github_ids: list[int]) -> list[Issue]:
        ...

    async def list_by_repository_id(self, repository_id: int) -> list[Issue]:
        ...

    async def add_many(self, issues: list[Issue]) -> None:
        ...
