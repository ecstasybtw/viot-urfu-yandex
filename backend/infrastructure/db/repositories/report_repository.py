from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.db.models import Report


class ReportRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, report_id: str) -> Report | None:
        return await self.session.get(Report, report_id)

    async def list_by_user_id(
        self, user_id: int, *, limit: int = 100, offset: int = 0,
    ) -> list[Report]:
        statement = (
            select(Report)
            .where(Report.user_id == user_id)
            .order_by(Report.created_at.desc(), Report.id.desc())
            .limit(limit).offset(offset)
        )
        result = await self.session.scalars(statement)
        return list(result.all())

    async def add(self, report: Report) -> Report:
        self.session.add(report)
        await self.session.flush()
        return report
