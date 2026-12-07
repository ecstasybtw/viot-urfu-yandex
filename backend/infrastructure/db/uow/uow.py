from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.interfaces.repositories.oauth_attempt_repository_protocol import OAuthAttemptRepositoryProtocol
from application.interfaces.repositories.user_repository_protocol import UserRepositoryProtocol
from infrastructure.db.repositories.oauth_attempt_repository import OAuthAttemptRepository
from infrastructure.db.repositories.user_repository import UserRepository


class SqlAlchemyUnitOfWork:
    user_repository: UserRepositoryProtocol
    oauth_attempt_repository: OAuthAttemptRepositoryProtocol

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def __aenter__(self) -> Self:
        self.session = self.session_factory()
        self.user_repository = UserRepository(self.session)
        self.oauth_attempt_repository = OAuthAttemptRepository(self.session)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        try:
            await self.rollback()
        finally:
            await self.session.close()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
