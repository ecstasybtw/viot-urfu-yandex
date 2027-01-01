from typing import Protocol

from infrastructure.db.models import Repository


class RepositoryRepositoryProtocol(Protocol):
    async def get_by_github_id(self, github_id: int) -> Repository | None:
        ...

    async def get_by_github_ids(self, github_ids: list[int]) -> list[Repository]:
        ...

    async def add(self, repository: Repository) -> Repository:
        ...
