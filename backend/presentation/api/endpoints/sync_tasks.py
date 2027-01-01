from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, Response

from application.exceptions.github_sync import (
    RepositoryNotFoundError,
    SyncQueueUnavailableError,
    SyncTaskNotFoundError,
)
from application.exceptions.repository import RepositoryTrackingNotFoundError
from application.schemas.auth import CurrentUser
from application.schemas.sync_task import SyncTaskResponse
from application.services.sync_task_service import SyncTaskService
from presentation.api.dependencies.auth_dependencies import get_current_user
from presentation.api.dependencies.sync_task_dependencies import get_sync_task_service

router = APIRouter(prefix='/api', tags=['Sync tasks'])


@router.post('/repositories/{repository_id}/sync', status_code=202, response_model=SyncTaskResponse)
async def start_sync(
    response: Response,
    repository_id: int = Path(gt=0),
    user: CurrentUser = Depends(get_current_user),
    service: SyncTaskService = Depends(get_sync_task_service),
) -> SyncTaskResponse:
    try:
        task = await service.create(user.github_id, repository_id)
    except RepositoryTrackingNotFoundError as exc:
        raise HTTPException(404, str(exc)) from None
    except RepositoryNotFoundError as exc:
        raise HTTPException(500, str(exc)) from None
    except SyncQueueUnavailableError:
        raise HTTPException(503, 'Sync queue unavailable') from None
    response.headers['Location'] = f'/api/sync-tasks/{task.id}'
    return task


@router.get('/sync-tasks/{task_id}', response_model=SyncTaskResponse)
async def get_sync_task(
    task_id: UUID,
    user: CurrentUser = Depends(get_current_user),
    service: SyncTaskService = Depends(get_sync_task_service),
) -> SyncTaskResponse:
    try:
        return await service.get(user.github_id, str(task_id))
    except SyncTaskNotFoundError as exc:
        raise HTTPException(404, str(exc)) from None
