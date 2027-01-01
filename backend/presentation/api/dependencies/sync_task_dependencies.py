from fastapi import Request

from application.services.sync_task_service import SyncTaskService
from config import settings
from infrastructure.db.uow.uow import SqlAlchemyUnitOfWork
from infrastructure.integrations.ymq_sync_queue import YmqSyncQueue


def get_sync_task_service(request: Request) -> SyncTaskService:
    return SyncTaskService(
        uow=SqlAlchemyUnitOfWork(request.app.state.db_session_factory),
        queue=YmqSyncQueue(settings.sync_queue_url, settings.sync_queue_endpoint),
    )
