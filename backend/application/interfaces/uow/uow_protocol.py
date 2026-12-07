from types import TracebackType
from typing import Protocol, Self

from application.interfaces.repositories.oauth_attempt_repository_protocol import OAuthAttemptRepositoryProtocol
from application.interfaces.repositories.user_repository_protocol import UserRepositoryProtocol


class UnitOfWorkProtocol(Protocol):
    user_repository: UserRepositoryProtocol
    oauth_attempt_repository: OAuthAttemptRepositoryProtocol

    async def __aenter__(self) -> Self:
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        ...

    async def commit(self) -> None:
        ...

    async def rollback(self) -> None:
        ...
