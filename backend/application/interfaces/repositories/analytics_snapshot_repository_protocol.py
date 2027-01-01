from datetime import datetime
from typing import Protocol

from infrastructure.db.models import AnalyticsSnapshot


class AnalyticsSnapshotRepositoryProtocol(Protocol):
    async def get_by_sync_task_id(self, sync_task_id: str) -> AnalyticsSnapshot | None:
        ...

    async def get_latest_by_repository_id(self, repository_id: int) -> AnalyticsSnapshot | None:
        ...

    async def list_by_repository_id(
        self, repository_id: int, *, limit: int = 100, offset: int = 0,
    ) -> list[AnalyticsSnapshot]:
        ...

    async def list_for_export(
        self, repository_id: int, *, start: datetime | None, end: datetime, limit: int,
    ) -> list[AnalyticsSnapshot]:
        ...

    async def add(self, snapshot: AnalyticsSnapshot) -> AnalyticsSnapshot:
        ...
