from fastapi import Request

from application.services.report_export_service import ReportExportService
from application.services.report_service import ReportService
from config import settings
from infrastructure.db.uow.uow import SqlAlchemyUnitOfWork
from infrastructure.integrations.s3_report_storage import S3ReportStorage
from infrastructure.integrations.ymq_sync_queue import YmqSyncQueue


def get_report_service(request: Request) -> ReportService:
    return ReportService(
        uow=SqlAlchemyUnitOfWork(request.app.state.db_session_factory),
        queue=YmqSyncQueue(settings.report_queue_url, settings.sync_queue_endpoint),
        storage=S3ReportStorage(settings.report_storage_bucket, settings.report_storage_endpoint),
        download_expires_in=settings.report_download_expires_in,
    )


def get_report_export_service(request: Request) -> ReportExportService:
    return ReportExportService(
        uow=SqlAlchemyUnitOfWork(request.app.state.db_session_factory),
        storage=S3ReportStorage(settings.report_storage_bucket, settings.report_storage_endpoint),
    )
