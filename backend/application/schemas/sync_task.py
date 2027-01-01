from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from infrastructure.db.models.task_status import TaskStatus


class SyncTaskResponse(BaseModel, from_attributes=True):
    id: UUID
    repository_id: int
    status: TaskStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_message: str | None


class SyncTaskMessage(BaseModel):
    task_id: UUID
