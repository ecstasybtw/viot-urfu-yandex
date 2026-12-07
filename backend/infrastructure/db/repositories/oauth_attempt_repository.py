from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import OAuthAttempt


class OAuthAttemptRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_state_hash(self, state_hash: str) -> OAuthAttempt | None:
        return await self.session.get(OAuthAttempt, state_hash)

    async def add(self, attempt: OAuthAttempt) -> OAuthAttempt:
        self.session.add(attempt)
        await self.session.flush()
        return attempt

    async def delete(self, attempt: OAuthAttempt) -> None:
        await self.session.delete(attempt)
        await self.session.flush()
