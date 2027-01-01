from datetime import datetime, timezone

from application.exceptions.github_sync import SyncQueueUnavailableError
from application.exceptions.report import ReportNotFoundError, ReportNotReadyError
from application.interfaces.integrations.report_queue_protocol import ReportQueueProtocol
from application.interfaces.integrations.report_storage_protocol import ReportStorageProtocol
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.schemas.report import ReportCreate, ReportDownloadResponse, ReportMessage, ReportResponse
from application.services.repository_access import require_tracked_repository
from infrastructure.db.models import Report
from infrastructure.db.models.task_status import TaskStatus


class ReportService:
    def __init__(
        self, uow: UnitOfWorkProtocol, queue: ReportQueueProtocol,
        storage: ReportStorageProtocol, download_expires_in: int,
    ) -> None:
        self.uow = uow
        self.queue = queue
        self.storage = storage
        self.download_expires_in = download_expires_in

    async def create(self, user_id: int, repository_id: int, data: ReportCreate) -> ReportResponse:
        async with self.uow as uow:
            await require_tracked_repository(uow, user_id, repository_id)
            report = await uow.report_repository.add(Report(
                user_id=user_id, repository_id=repository_id,
                parameters=data.model_dump(mode='json', exclude_none=True),
            ))
            response = ReportResponse.model_validate(report)
            await uow.commit()
        try:
            await self.queue.publish(ReportMessage(report_id=response.id))
        except SyncQueueUnavailableError:
            async with self.uow as uow:
                report = await uow.report_repository.get_by_id(str(response.id))
                if report is not None and report.status == TaskStatus.PENDING:
                    report.status = TaskStatus.FAILED
                    report.error_message = 'Could not confirm publication to the report queue'
                    report.finished_at = datetime.now(timezone.utc)
                    await uow.commit()
            raise
        return response

    async def list_reports(self, user_id: int, *, limit: int, offset: int) -> list[ReportResponse]:
        async with self.uow as uow:
            reports = await uow.report_repository.list_by_user_id(user_id, limit=limit, offset=offset)
            return [ReportResponse.model_validate(report) for report in reports]

    async def get(self, user_id: int, report_id: str) -> ReportResponse:
        async with self.uow as uow:
            report = await self._get_owned_report(uow, user_id, report_id)
            return ReportResponse.model_validate(report)

    async def download(self, user_id: int, report_id: str) -> ReportDownloadResponse:
        async with self.uow as uow:
            report = await self._get_owned_report(uow, user_id, report_id)
            if report.status != TaskStatus.COMPLETED:
                raise ReportNotReadyError('Report is not ready')
            if not report.object_key:
                raise RuntimeError('Completed report is missing its object key')
            key = report.object_key

        url = await self.storage.get_download_url(key, self.download_expires_in)
        return ReportDownloadResponse(url=url, expires_in=self.download_expires_in)

    @staticmethod
    async def _get_owned_report(uow: UnitOfWorkProtocol, user_id: int, report_id: str) -> Report:
        report = await uow.report_repository.get_by_id(report_id)
        if report is None or report.user_id != user_id:
            raise ReportNotFoundError('Report not found')
        return report
