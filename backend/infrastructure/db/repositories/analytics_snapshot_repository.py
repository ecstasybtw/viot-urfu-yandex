from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import AnalyticsSnapshot


class AnalyticsSnapshotRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_sync_task_id(self, sync_task_id: str) -> AnalyticsSnapshot | None:
        return await self.session.get(AnalyticsSnapshot, sync_task_id)

    async def get_latest_by_repository_id(self, repository_id: int) -> AnalyticsSnapshot | None:
        statement = (
            select(AnalyticsSnapshot)
            .where(AnalyticsSnapshot.repository_id == repository_id)
            .order_by(AnalyticsSnapshot.created_at.desc(), AnalyticsSnapshot.sync_task_id.desc())
            .limit(1)
        )
        return await self.session.scalar(statement)

    async def list_by_repository_id(
        self, repository_id: int, *, limit: int = 100, offset: int = 0,
    ) -> list[AnalyticsSnapshot]:
        statement = (
            select(AnalyticsSnapshot)
            .where(AnalyticsSnapshot.repository_id == repository_id)
            .order_by(AnalyticsSnapshot.created_at.desc(), AnalyticsSnapshot.sync_task_id.desc())
            .limit(limit).offset(offset)
        )
        result = await self.session.scalars(statement)
        return list(result.all())

    async def list_for_export(
        self, repository_id: int, *, start: datetime | None, end: datetime, limit: int,
    ) -> list[AnalyticsSnapshot]:
        statement = select(AnalyticsSnapshot).where(
            AnalyticsSnapshot.repository_id == repository_id,
            AnalyticsSnapshot.created_at <= end,
        )
        if start is not None:
            statement = statement.where(AnalyticsSnapshot.created_at >= start)
        result = await self.session.scalars(
            statement.order_by(AnalyticsSnapshot.created_at, AnalyticsSnapshot.sync_task_id).limit(limit),
        )
        return list(result.all())

    async def add(self, snapshot: AnalyticsSnapshot) -> AnalyticsSnapshot:
        self.session.add(snapshot)
        await self.session.flush()
        return snapshot
