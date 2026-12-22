from fastapi import APIRouter, Depends, HTTPException, Path

from application.exceptions.github_sync import RepositoryNotFoundError
from application.exceptions.repository import RepositoryTrackingNotFoundError
from application.exceptions.repository_data import IssueNotFoundError, PullRequestNotFoundError
from application.schemas.auth import CurrentUser
from application.schemas.repository_data import IssueResponse, PullRequestResponse, PullRequestReviewResponse
from application.services.repository_data_service import RepositoryDataService
from presentation.api.dependencies.auth_dependencies import get_current_user
from presentation.api.dependencies.repository_dependencies import get_repository_data_service


router = APIRouter(
    prefix='/api/repositories/{repository_id}',
    tags=['Repository data'],
    responses={
        401: {'description': 'Missing, invalid or expired access token'},
        404: {'description': 'Tracking or requested repository data not found'},
        500: {'description': 'Tracked repository data is missing'},
    },
)


@router.get('/pull-requests', response_model=list[PullRequestResponse])
async def list_pull_requests(
    repository_id: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryDataService = Depends(get_repository_data_service),
) -> list[PullRequestResponse]:
    try:
        return await service.list_pull_requests(current_user.github_id, repository_id)
    except RepositoryTrackingNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.get('/pull-requests/{number}', response_model=PullRequestResponse)
async def get_pull_request(
    repository_id: int = Path(gt=0),
    number: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryDataService = Depends(get_repository_data_service),
) -> PullRequestResponse:
    try:
        return await service.get_pull_request(current_user.github_id, repository_id, number)
    except (RepositoryTrackingNotFoundError, PullRequestNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.get('/pull-requests/{number}/reviews', response_model=list[PullRequestReviewResponse])
async def list_pull_request_reviews(
    repository_id: int = Path(gt=0),
    number: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryDataService = Depends(get_repository_data_service),
) -> list[PullRequestReviewResponse]:
    try:
        return await service.list_reviews(current_user.github_id, repository_id, number)
    except (RepositoryTrackingNotFoundError, PullRequestNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.get('/issues', response_model=list[IssueResponse])
async def list_issues(
    repository_id: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryDataService = Depends(get_repository_data_service),
) -> list[IssueResponse]:
    try:
        return await service.list_issues(current_user.github_id, repository_id)
    except RepositoryTrackingNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.get('/issues/{number}', response_model=IssueResponse)
async def get_issue(
    repository_id: int = Path(gt=0),
    number: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryDataService = Depends(get_repository_data_service),
) -> IssueResponse:
    try:
        return await service.get_issue(current_user.github_id, repository_id, number)
    except (RepositoryTrackingNotFoundError, IssueNotFoundError) as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None
