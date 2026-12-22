from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import Issue


class IssueRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_repository_and_number(self, repository_id: int, number: int) -> Issue | None:
        statement = select(Issue).where(
            Issue.repository_id == repository_id, Issue.number == number,
        )
        result = await self.session.scalars(statement)
        return result.one_or_none()

    async def get_by_github_ids(self, github_ids: list[int]) -> list[Issue]:
        ids = list(dict.fromkeys(github_ids))
        items: list[Issue] = []
        for offset in range(0, len(ids), 500):
            statement = select(Issue).where(Issue.github_id.in_(ids[offset:offset + 500]))
            result = await self.session.scalars(statement)
            items.extend(result.all())
        return items

    async def list_by_repository_id(self, repository_id: int) -> list[Issue]:
        statement = (
            select(Issue)
            .where(Issue.repository_id == repository_id)
            .order_by(Issue.number, Issue.github_id)
        )
        result = await self.session.scalars(statement)
        return list(result.all())

    async def add_many(self, issues: list[Issue]) -> None:
        if issues:
            self.session.add_all(issues)
            await self.session.flush()
