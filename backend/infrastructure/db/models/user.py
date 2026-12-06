from datetime import datetime, timezone

from infrastructure.db.base import Base
from sqlalchemy.orm import mapped_column, Mapped
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp


class User(Base):
    __tablename__ = 'user'

    github_id: Mapped[int] = mapped_column(UInt64, primary_key=True, autoincrement=False)
    login: Mapped[str]
    avatar_url: Mapped[str]
    name: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
