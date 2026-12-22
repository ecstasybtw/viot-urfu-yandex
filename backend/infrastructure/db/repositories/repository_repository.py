from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import Repository


class RepositoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_github_id(self, github_id: int) -> Repository | None:
        return await self.session.get(Repository, github_id)

    async def get_by_github_ids(self, github_ids: list[int]) -> list[Repository]:
        ids = list(dict.fromkeys(github_ids))
        items: list[Repository] = []
        for offset in range(0, len(ids), 500):
            statement = select(Repository).where(Repository.github_id.in_(ids[offset:offset + 500]))
            result = await self.session.scalars(statement)
            items.extend(result.all())
        return items

    async def add(self, repository: Repository) -> Repository:
        self.session.add(repository)
        await self.session.flush()
        return repository
