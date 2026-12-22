from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Enum, Index, String
from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp

from infrastructure.db.base import Base
from infrastructure.db.models.task_status import TaskStatus


class SyncTask(Base):
    __tablename__ = 'sync_task'
    __table_args__ = (
        Index('ix_sync_task_repository_created', 'repository_id', 'created_at'),
        Index('ix_sync_task_user_created', 'user_id', 'created_at'),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    repository_id: Mapped[int] = mapped_column(UInt64)
    user_id: Mapped[int] = mapped_column(UInt64)
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, native_enum=False, validate_strings=True,
             values_callable=lambda enum: [item.value for item in enum]),
        default=TaskStatus.PENDING,
    )
    error_message: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True), default=lambda: datetime.now(timezone.utc),
    )
    started_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
