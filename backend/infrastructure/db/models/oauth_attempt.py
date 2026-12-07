from datetime import datetime, timezone

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from ydb_sqlalchemy.sqlalchemy.types import YqlTimestamp

from infrastructure.db.base import Base


class OAuthAttempt(Base):
    __tablename__ = 'oauth_attempt'

    state_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        YqlTimestamp(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    expires_at: Mapped[datetime] = mapped_column(YqlTimestamp(timezone=True))
