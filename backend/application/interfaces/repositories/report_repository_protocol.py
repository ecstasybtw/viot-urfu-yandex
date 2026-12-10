from typing import Protocol

from infrastructure.db.models import Report


class ReportRepositoryProtocol(Protocol):
    async def get_by_id(self, report_id: str) -> Report | None:
        ...

    async def list_by_user_id(
        self, user_id: int, *, limit: int = 100, offset: int = 0,
    ) -> list[Report]:
        ...

    async def add(self, report: Report) -> Report:
        ...
