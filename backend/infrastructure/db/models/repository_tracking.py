from datetime import datetime, timezone

from sqlalchemy import JSON, Index
from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp

from infrastructure.db.base import Base


class RepositoryTracking(Base):
    __tablename__ = 'repository_tracking'
    __table_args__ = (Index('ix_repository_tracking_repository_id', 'repository_id'),)

    user_id: Mapped[int] = mapped_column(UInt64, primary_key=True, autoincrement=False)
    repository_id: Mapped[int] = mapped_column(UInt64, primary_key=True, autoincrement=False)
    settings: Mapped[dict[str, object]] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True), default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True), default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
