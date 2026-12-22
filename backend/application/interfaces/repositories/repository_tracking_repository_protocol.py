from typing import Protocol

from infrastructure.db.models import RepositoryTracking


class RepositoryTrackingRepositoryProtocol(Protocol):
    async def get(self, user_id: int, repository_id: int) -> RepositoryTracking | None:
        ...

    async def list_by_user_id(self, user_id: int) -> list[RepositoryTracking]:
        ...

    async def add(self, tracking: RepositoryTracking) -> RepositoryTracking:
        ...

    async def delete(self, tracking: RepositoryTracking) -> None:
        ...
