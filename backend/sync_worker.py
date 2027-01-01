import asyncio
from datetime import timedelta

from fastapi import Depends, FastAPI, HTTPException, Response

from application.exceptions.github_sync import SyncTaskAlreadyRunningError
from application.schemas.queue_event import QueueBatch
from application.schemas.sync_task import SyncTaskMessage
from application.services.github_sync_service import GitHubSyncService
from config import settings
from infrastructure.db.connection import lifespan
from presentation.api.dependencies.github_sync_dependencies import get_github_sync_service


app = FastAPI(lifespan=lifespan)


@app.post('/', status_code=204, response_class=Response)
async def consume(
    batch: QueueBatch[SyncTaskMessage],
    service: GitHubSyncService = Depends(get_github_sync_service),
) -> Response:
    try:
        # Bound the whole trigger invocation, including batches with multiple messages.
        async with asyncio.timeout(settings.sync_worker_timeout):
            for event in batch.messages:
                await service.sync(
                    str(event.details.message.body.task_id),
                    access_token=settings.github_sync_access_token,
                    reclaim_after=timedelta(seconds=settings.sync_worker_timeout + 60),
                )
    except SyncTaskAlreadyRunningError:
        raise HTTPException(503, 'Sync task is already running') from None
    except TimeoutError:
        raise HTTPException(504, 'Sync worker timed out') from None
    return Response(status_code=204)
