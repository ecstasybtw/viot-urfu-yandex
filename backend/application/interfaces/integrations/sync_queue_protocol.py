from typing import Protocol

from application.schemas.sync_task import SyncTaskMessage


class SyncQueueProtocol(Protocol):
    async def publish(self, message: SyncTaskMessage) -> None:
        ...
