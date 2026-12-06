from typing import Protocol

from infrastructure.db.models import User


class UserRepositoryProtocol(Protocol):
    async def get_by_github_id(self, github_id: int) -> User | None:
        ...

    async def add_user(self, user: User) -> User:
        ...
