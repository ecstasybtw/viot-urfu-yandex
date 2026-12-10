from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import Repository


class RepositoryRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_github_id(self, github_id: int) -> Repository | None:
        return await self.session.get(Repository, github_id)

    async def add(self, repository: Repository) -> Repository:
        self.session.add(repository)
        await self.session.flush()
        return repository
