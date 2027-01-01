from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response

from application.exceptions.github_sync import RepositoryNotFoundError, SyncQueueUnavailableError
from application.exceptions.report import ReportNotFoundError, ReportNotReadyError, ReportStorageError
from application.exceptions.repository import RepositoryTrackingNotFoundError
from application.schemas.auth import CurrentUser
from application.schemas.report import ReportCreate, ReportDownloadResponse, ReportResponse
from application.services.report_service import ReportService
from presentation.api.dependencies.auth_dependencies import get_current_user
from presentation.api.dependencies.report_dependencies import get_report_service


router = APIRouter(prefix='/api', tags=['Reports'])


@router.post('/repositories/{repository_id}/reports', status_code=202, response_model=ReportResponse)
async def create_report(
    response: Response,
    repository_id: int = Path(gt=0),
    data: ReportCreate = ReportCreate(),
    user: CurrentUser = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> ReportResponse:
    try:
        report = await service.create(user.github_id, repository_id, data)
    except RepositoryTrackingNotFoundError as exc:
        raise HTTPException(404, str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(500, 'Tracked repository data is missing') from None
    except SyncQueueUnavailableError:
        raise HTTPException(503, 'Report queue unavailable') from None
    response.headers['Location'] = f'/api/reports/{report.id}'
    return report


@router.get('/reports', response_model=list[ReportResponse])
async def list_reports(
    limit: int = Query(default=100, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: CurrentUser = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> list[ReportResponse]:
    return await service.list_reports(user.github_id, limit=limit, offset=offset)


@router.get('/reports/{report_id}', response_model=ReportResponse)
async def get_report(
    report_id: UUID,
    user: CurrentUser = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> ReportResponse:
    try:
        return await service.get(user.github_id, str(report_id))
    except ReportNotFoundError as exc:
        raise HTTPException(404, str(exc)) from None


@router.get('/reports/{report_id}/download', response_model=ReportDownloadResponse)
async def download_report(
    report_id: UUID,
    response: Response,
    user: CurrentUser = Depends(get_current_user),
    service: ReportService = Depends(get_report_service),
) -> ReportDownloadResponse:
    try:
        result = await service.download(user.github_id, str(report_id))
    except ReportNotFoundError as exc:
        raise HTTPException(404, str(exc)) from None
    except ReportNotReadyError as exc:
        raise HTTPException(409, str(exc)) from None
    except ReportStorageError:
        raise HTTPException(503, 'Report storage unavailable') from None
    response.headers['Cache-Control'] = 'no-store'
    return result
