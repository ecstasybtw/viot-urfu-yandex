import asyncio
from datetime import timedelta

from fastapi import Depends, FastAPI, HTTPException, Response

from application.exceptions.report import ReportRunningError
from application.schemas.queue_event import QueueBatch
from application.schemas.report import ReportMessage
from application.services.report_export_service import ReportExportService
from config import settings
from infrastructure.db.connection import lifespan
from presentation.api.dependencies.report_dependencies import get_report_export_service


app = FastAPI(lifespan=lifespan)


@app.post('/', status_code=204, response_class=Response)
async def consume(
    batch: QueueBatch[ReportMessage],
    service: ReportExportService = Depends(get_report_export_service),
) -> Response:
    try:
        async with asyncio.timeout(settings.report_worker_timeout):
            for event in batch.messages:
                await service.export(
                    str(event.details.message.body.report_id),
                    reclaim_after=timedelta(seconds=settings.report_worker_timeout + 60),
                )
    except ReportRunningError:
        raise HTTPException(503, 'Report export is already running') from None
    except TimeoutError:
        raise HTTPException(504, 'Report worker timed out') from None
    return Response(status_code=204)
