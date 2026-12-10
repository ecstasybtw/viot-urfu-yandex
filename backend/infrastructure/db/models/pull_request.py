from datetime import datetime

from sqlalchemy import Index
from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp

from infrastructure.db.base import Base


class PullRequest(Base):
    __tablename__ = 'pull_request'
    __table_args__ = (Index('ix_pull_request_repository_number', 'repository_id', 'number'),)

    github_id: Mapped[int] = mapped_column(UInt64, primary_key=True, autoincrement=False)
    repository_id: Mapped[int] = mapped_column(UInt64)
    number: Mapped[int] = mapped_column(UInt64)
    title: Mapped[str]
    html_url: Mapped[str]
    author_id: Mapped[int | None] = mapped_column(UInt64)
    author_login: Mapped[str | None]
    state: Mapped[str]
    is_draft: Mapped[bool]
    created_at: Mapped[datetime] = mapped_column(YqlTimestamp(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(YqlTimestamp(timezone=True))
    closed_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
    merged_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
