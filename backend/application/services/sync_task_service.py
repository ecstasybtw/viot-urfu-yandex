from datetime import datetime, timezone

from application.exceptions.github_sync import (
    RepositoryNotFoundError,
    SyncQueueUnavailableError,
    SyncTaskNotFoundError,
)
from application.exceptions.repository import RepositoryTrackingNotFoundError
from application.interfaces.integrations.sync_queue_protocol import SyncQueueProtocol
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.schemas.sync_task import SyncTaskMessage, SyncTaskResponse
from infrastructure.db.models import SyncTask
from infrastructure.db.models.task_status import TaskStatus


class SyncTaskService:
    def __init__(self, uow: UnitOfWorkProtocol, queue: SyncQueueProtocol) -> None:
        self.uow = uow
        self.queue = queue

    async def create(self, user_id: int, repository_id: int) -> SyncTaskResponse:
        async with self.uow as uow:
            tracking = await uow.repository_tracking_repository.get(user_id, repository_id)
            if tracking is None:
                raise RepositoryTrackingNotFoundError('Repository tracking not found')
            if await uow.repository_repository.get_by_github_id(repository_id) is None:
                raise RepositoryNotFoundError('Tracked repository data is missing')
            task = await uow.sync_task_repository.add(
                SyncTask(user_id=user_id, repository_id=repository_id),
            )
            result = SyncTaskResponse.model_validate(task)
            await uow.commit()

        try:
            await self.queue.publish(SyncTaskMessage(task_id=result.id))
        except SyncQueueUnavailableError:
            async with self.uow as uow:
                task = await uow.sync_task_repository.get_by_id(str(result.id))
                # A worker may already have received the message despite a publisher timeout.
                if task is not None and task.status == TaskStatus.PENDING:
                    task.status = TaskStatus.FAILED
                    task.error_message = 'Could not confirm publication to the sync queue'
                    task.finished_at = datetime.now(timezone.utc)
                    await uow.commit()
            raise
        return result

    async def get(self, user_id: int, task_id: str) -> SyncTaskResponse:
        async with self.uow as uow:
            task = await uow.sync_task_repository.get_by_id(task_id)
            if task is None or task.user_id != user_id:
                raise SyncTaskNotFoundError('Sync task not found')
            return SyncTaskResponse.model_validate(task)
