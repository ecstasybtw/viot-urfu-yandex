from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import UInt64, YqlTimestamp

from infrastructure.db.base import Base


class Repository(Base):
    __tablename__ = 'repository'

    github_id: Mapped[int] = mapped_column(UInt64, primary_key=True, autoincrement=False)
    owner_login: Mapped[str]
    name: Mapped[str]
    full_name: Mapped[str]
    description: Mapped[str | None]
    html_url: Mapped[str]
    is_private: Mapped[bool]
    is_archived: Mapped[bool]
    default_branch: Mapped[str]
    stars_count: Mapped[int] = mapped_column(UInt64)
    forks_count: Mapped[int] = mapped_column(UInt64)
    created_at: Mapped[datetime] = mapped_column(YqlTimestamp(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(YqlTimestamp(timezone=True))
    last_synced_at: Mapped[datetime | None] = mapped_column(YqlTimestamp(timezone=True))
