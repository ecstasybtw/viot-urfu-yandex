from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import RepositoryTracking


class RepositoryTrackingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, user_id: int, repository_id: int) -> RepositoryTracking | None:
        return await self.session.get(RepositoryTracking, (user_id, repository_id))

    async def list_by_user_id(self, user_id: int) -> list[RepositoryTracking]:
        statement = (
            select(RepositoryTracking)
            .where(RepositoryTracking.user_id == user_id)
            .order_by(RepositoryTracking.repository_id)
        )
        result = await self.session.scalars(statement)
        return list(result.all())

    async def add(self, tracking: RepositoryTracking) -> RepositoryTracking:
        self.session.add(tracking)
        await self.session.flush()
        return tracking

    async def delete(self, tracking: RepositoryTracking) -> None:
        await self.session.delete(tracking)
        await self.session.flush()
