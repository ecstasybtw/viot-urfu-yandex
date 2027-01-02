import csv
from asyncio import CancelledError
from datetime import datetime, time, timedelta, timezone
from io import StringIO
from uuid import uuid4

from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError

from application.exceptions.report import ReportNotFoundError, ReportRunningError, ReportStorageError
from application.interfaces.integrations.report_storage_protocol import ReportStorageProtocol
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.schemas.analytics import AnalyticsSnapshotResponse
from application.schemas.report import ReportCreate
from application.services.analytics_service import AnalyticsService
from infrastructure.db.models.task_status import TaskStatus

MAX_REPORT_ROWS = 10_000


class ReportExportService:
    def __init__(self, uow: UnitOfWorkProtocol, storage: ReportStorageProtocol) -> None:
        self.uow = uow
        self.storage = storage

    async def export(self, report_id: str, *, reclaim_after: timedelta) -> None:
        async with self.uow as uow:
            report = await uow.report_repository.get_by_id(report_id)
            if report is None:
                raise ReportNotFoundError('Report not found')
            if report.status == TaskStatus.COMPLETED:
                return
            started_at = datetime.now(timezone.utc)
            if report.status == TaskStatus.RUNNING and (
                report.started_at is None or started_at - report.started_at < reclaim_after
            ):
                raise ReportRunningError('Report export is already running')
            repository_id, created_at = report.repository_id, report.created_at
            parameters = report.parameters
            report.status = TaskStatus.RUNNING
            report.started_at = started_at
            report.finished_at = None
            report.error_message = None
            await uow.commit()

        try:
            period = ReportCreate.model_validate(parameters)
            start = datetime.combine(period.date_from, time.min, timezone.utc) if period.date_from else None
            end = created_at
            if period.date_to:
                end = min(end, datetime.combine(period.date_to, time.max, timezone.utc))

            async with self.uow as uow:
                snapshots = await uow.analytics_snapshot_repository.list_for_export(
                    repository_id, start=start, end=end, limit=MAX_REPORT_ROWS + 1,
                )
                if len(snapshots) > MAX_REPORT_ROWS:
                    content = None
                else:
                    output = StringIO(newline='')
                    writer = csv.DictWriter(output, fieldnames=list(AnalyticsSnapshotResponse.model_fields))
                    writer.writeheader()
                    for snapshot in snapshots:
                        writer.writerow(AnalyticsService.to_response(snapshot).model_dump(mode='json'))
                    content = output.getvalue().encode('utf-8')

            if content is None:
                await self._finish(report_id, started_at, error='Report exceeds 10000 rows. Choose a shorter period')
                return

            # Each attempt has its own key so a late upload cannot overwrite a completed report.
            key = f'reports/{report_id}/{uuid4()}.csv'
            await self.storage.upload_csv(key, content)
            await self._finish(report_id, started_at, key=key)
        except ValidationError:
            await self._finish(report_id, started_at, error='Invalid stored report parameters or snapshot data')
        except (ReportStorageError, SQLAlchemyError, CancelledError):
            await self._finish(report_id, started_at, error='Report export interrupted or unavailable')
            raise

    async def _finish(
        self, report_id: str, started_at: datetime, *, key: str | None = None, error: str | None = None,
    ) -> None:
        async with self.uow as uow:
            report = await uow.report_repository.get_by_id(report_id)
            if report is None:
                raise ReportNotFoundError('Report not found')
            if report.status != TaskStatus.RUNNING or report.started_at != started_at:
                raise ReportRunningError('Report export attempt is no longer active')
            report.object_key = key
            report.status = TaskStatus.FAILED if error else TaskStatus.COMPLETED
            report.error_message = error
            report.finished_at = datetime.now(timezone.utc)
            await uow.commit()
