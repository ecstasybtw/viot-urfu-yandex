from datetime import datetime, timezone

from sqlalchemy import Index, String
from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp

from infrastructure.db.base import Base


class AnalyticsSnapshot(Base):
    __tablename__ = 'analytics_snapshot'
    __table_args__ = (Index('ix_analytics_snapshot_repository_created', 'repository_id', 'created_at'),)

    # One snapshot per sync task, including repeated message deliveries.
    sync_task_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    repository_id: Mapped[int] = mapped_column(UInt64)
    created_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True), default=lambda: datetime.now(timezone.utc),
    )
    open_pr_count: Mapped[int] = mapped_column(UInt64)
    merged_pr_count: Mapped[int] = mapped_column(UInt64)
    closed_unmerged_pr_count: Mapped[int] = mapped_column(UInt64)
    reviews_count: Mapped[int] = mapped_column(UInt64)
    reviewed_pr_count: Mapped[int] = mapped_column(UInt64)
    open_issue_count: Mapped[int] = mapped_column(UInt64)
    closed_issue_count: Mapped[int] = mapped_column(UInt64)
    commented_issue_count: Mapped[int] = mapped_column(UInt64)
    stars_count: Mapped[int] = mapped_column(UInt64)
    forks_count: Mapped[int] = mapped_column(UInt64)
