from typing import Protocol

from infrastructure.db.models import SyncTask


class SyncTaskRepositoryProtocol(Protocol):
    async def get_by_id(self, task_id: str) -> SyncTask | None:
        ...

    async def list_by_repository_id(
        self, repository_id: int, *, limit: int = 100, offset: int = 0,
    ) -> list[SyncTask]:
        ...

    async def add(self, task: SyncTask) -> SyncTask:
        ...
