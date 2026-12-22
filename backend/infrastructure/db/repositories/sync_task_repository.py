from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import SyncTask


class SyncTaskRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, task_id: str) -> SyncTask | None:
        return await self.session.get(SyncTask, task_id)

    async def list_by_repository_id(
        self, repository_id: int, *, limit: int = 100, offset: int = 0,
    ) -> list[SyncTask]:
        statement = (
            select(SyncTask)
            .where(SyncTask.repository_id == repository_id)
            .order_by(SyncTask.created_at.desc(), SyncTask.id.desc())
            .limit(limit).offset(offset)
        )
        result = await self.session.scalars(statement)
        return list(result.all())

    async def add(self, task: SyncTask) -> SyncTask:
        self.session.add(task)
        await self.session.flush()
        return task
