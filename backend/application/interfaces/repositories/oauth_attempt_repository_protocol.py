from typing import Protocol

from infrastructure.db.models import OAuthAttempt


class OAuthAttemptRepositoryProtocol(Protocol):
    async def get_by_state_hash(self, state_hash: str) -> OAuthAttempt | None:
        ...

    async def add(self, attempt: OAuthAttempt) -> OAuthAttempt:
        ...

    async def delete(self, attempt: OAuthAttempt) -> None:
        ...
