from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import User


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_github_id(self, github_id: int) -> User | None:
        return await self.session.get(User, github_id)

    async def add_user(self, user: User) -> User:
        self.session.add(user)
        await self.session.flush()
        return user
