from typing import Protocol

from application.schemas.report import ReportMessage


class ReportQueueProtocol(Protocol):
    async def publish(self, message: ReportMessage) -> None:
        ...
