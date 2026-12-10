from datetime import datetime

from sqlalchemy import Index
from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp

from infrastructure.db.base import Base


class PullRequestReview(Base):
    __tablename__ = 'pull_request_review'
    __table_args__ = (Index('ix_pull_request_review_pull_request_id', 'pull_request_id'),)

    github_id: Mapped[int] = mapped_column(UInt64, primary_key=True, autoincrement=False)
    pull_request_id: Mapped[int] = mapped_column(UInt64)
    author_id: Mapped[int | None] = mapped_column(UInt64)
    author_login: Mapped[str | None]
    state: Mapped[str]
    html_url: Mapped[str]
    submitted_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
