from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Enum, Index, JSON, String
from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp

from infrastructure.db.base import Base
from infrastructure.db.models.task_status import TaskStatus


class Report(Base):
    __tablename__ = 'report'
    __table_args__ = (Index('ix_report_user_repository_created', 'user_id', 'repository_id', 'created_at'),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[int] = mapped_column(UInt64)
    repository_id: Mapped[int] = mapped_column(UInt64)
    parameters: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)
    format: Mapped[str] = mapped_column(default='csv')
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, native_enum=False, validate_strings=True,
             values_callable=lambda enum: [item.value for item in enum]),
        default=TaskStatus.PENDING,
    )
    object_key: Mapped[str | None]
    error_message: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True), default=lambda: datetime.now(timezone.utc),
    )
    started_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
