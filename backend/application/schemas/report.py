from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator

from infrastructure.db.models.task_status import TaskStatus


class ReportCreate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    date_from: date | None = None
    date_to: date | None = None

    @model_validator(mode='after')
    def validate_period(self) -> 'ReportCreate':
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError('date_from must be on or before date_to')
        return self


class ReportResponse(BaseModel, from_attributes=True):
    id: UUID
    repository_id: int
    parameters: ReportCreate
    format: str
    status: TaskStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_message: str | None


class ReportMessage(BaseModel):
    report_id: UUID


class ReportDownloadResponse(BaseModel):
    url: str
    expires_in: int
