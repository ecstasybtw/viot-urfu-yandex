from fastapi import APIRouter, Depends, HTTPException, Path, Query

from application.exceptions.analytics import AnalyticsSnapshotNotFoundError
from application.exceptions.github_sync import RepositoryNotFoundError
from application.exceptions.repository import RepositoryTrackingNotFoundError
from application.schemas.analytics import AnalyticsSnapshotResponse
from application.schemas.auth import CurrentUser
from application.services.analytics_service import AnalyticsService
from presentation.api.dependencies.auth_dependencies import get_current_user
from presentation.api.dependencies.repository_dependencies import get_analytics_service


router = APIRouter(
    prefix='/api/repositories/{repository_id}/analytics',
    tags=['Analytics'],
    responses={
        401: {'description': 'Missing, invalid or expired access token'},
        404: {'description': 'Repository tracking or analytics snapshot not found'},
        500: {'description': 'Tracked repository data is missing'},
    },
)


@router.get('', response_model=AnalyticsSnapshotResponse)
async def get_latest_analytics(
    repository_id: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service),
) -> AnalyticsSnapshotResponse:
    try:
        return await service.get_latest(current_user.github_id, repository_id)
    except (RepositoryTrackingNotFoundError, AnalyticsSnapshotNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.get('/history', response_model=list[AnalyticsSnapshotResponse])
async def list_analytics_history(
    repository_id: int = Path(gt=0),
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: AnalyticsService = Depends(get_analytics_service),
) -> list[AnalyticsSnapshotResponse]:
    try:
        return await service.list_history(current_user.github_id, repository_id, limit=limit, offset=offset)
    except RepositoryTrackingNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None
