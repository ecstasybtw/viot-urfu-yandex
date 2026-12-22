from fastapi import APIRouter, Depends, HTTPException, Path, Response

from application.exceptions.github import GitHubClientError, GitHubHTTPError, GitHubTimeoutError
from application.exceptions.github_sync import PrivateRepositoryNotSupportedError, RepositoryNotFoundError
from application.exceptions.repository import RepositoryAlreadyTrackedError, RepositoryTrackingNotFoundError
from application.schemas.auth import CurrentUser
from application.schemas.repository import (
    RepositoryTrackingCreate,
    RepositoryTrackingResponse,
    RepositoryTrackingUpdate,
)
from application.services.repository_tracking_service import RepositoryTrackingService
from presentation.api.dependencies.auth_dependencies import get_current_user
from presentation.api.dependencies.repository_dependencies import get_repository_tracking_service


router = APIRouter(prefix='/api/repositories', tags=['Repositories'])


@router.get(
    '',
    response_model=list[RepositoryTrackingResponse],
    responses={
        401: {'description': 'Missing, invalid or expired access token'},
        500: {'description': 'Tracked repository data is missing'},
    },
)
async def list_repository_tracking(
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryTrackingService = Depends(get_repository_tracking_service),
) -> list[RepositoryTrackingResponse]:
    try:
        return await service.list_tracking(user_id=current_user.github_id)
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.get(
    '/{repository_id}',
    response_model=RepositoryTrackingResponse,
    responses={
        401: {'description': 'Missing, invalid or expired access token'},
        404: {'description': 'Repository is not tracked by the current user'},
        500: {'description': 'Tracked repository data is missing'},
    },
)
async def get_repository_tracking(
    repository_id: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryTrackingService = Depends(get_repository_tracking_service),
) -> RepositoryTrackingResponse:
    try:
        return await service.get_tracking(
            user_id=current_user.github_id, repository_id=repository_id,
        )
    except RepositoryTrackingNotFoundError:
        raise HTTPException(status_code=404, detail='Repository tracking not found') from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.patch(
    '/{repository_id}',
    response_model=RepositoryTrackingResponse,
    responses={
        401: {'description': 'Missing, invalid or expired access token'},
        404: {'description': 'Repository is not tracked by the current user'},
        500: {'description': 'Tracked repository data is missing'},
    },
)
async def update_repository_tracking(
    data: RepositoryTrackingUpdate,
    repository_id: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryTrackingService = Depends(get_repository_tracking_service),
) -> RepositoryTrackingResponse:
    try:
        return await service.update_tracking(
            user_id=current_user.github_id, repository_id=repository_id, data=data,
        )
    except RepositoryTrackingNotFoundError:
        raise HTTPException(status_code=404, detail='Repository tracking not found') from None
    except RepositoryNotFoundError:
        raise HTTPException(status_code=500, detail='Tracked repository data is missing') from None


@router.delete(
    '/{repository_id}',
    status_code=204,
    response_class=Response,
    responses={
        401: {'description': 'Missing, invalid or expired access token'},
        404: {'description': 'Repository is not tracked by the current user'},
    },
)
async def delete_repository_tracking(
    repository_id: int = Path(gt=0),
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryTrackingService = Depends(get_repository_tracking_service),
) -> Response:
    try:
        await service.delete_tracking(
            user_id=current_user.github_id, repository_id=repository_id,
        )
    except RepositoryTrackingNotFoundError:
        raise HTTPException(status_code=404, detail='Repository tracking not found') from None
    return Response(status_code=204)


@router.post(
    '',
    response_model=RepositoryTrackingResponse,
    status_code=201,
    responses={
        400: {'description': 'Private repositories are not supported'},
        401: {'description': 'Missing, invalid or expired access token'},
        404: {'description': 'GitHub repository not found or inaccessible'},
        409: {'description': 'Repository is already tracked'},
        502: {'description': 'GitHub request failed or returned an invalid response'},
        503: {'description': 'GitHub request limit or access restriction'},
        504: {'description': 'GitHub request timed out'},
    },
)
async def add_repository_tracking(
    data: RepositoryTrackingCreate,
    current_user: CurrentUser = Depends(get_current_user),
    service: RepositoryTrackingService = Depends(get_repository_tracking_service),
) -> RepositoryTrackingResponse:
    try:
        return await service.add_tracking(user_id=current_user.github_id, data=data)
    except RepositoryAlreadyTrackedError:
        raise HTTPException(status_code=409, detail='Repository is already tracked') from None
    except PrivateRepositoryNotSupportedError:
        raise HTTPException(status_code=400, detail='Only public repositories are supported') from None
    except GitHubTimeoutError:
        raise HTTPException(status_code=504, detail='GitHub request timed out') from None
    except GitHubHTTPError as exc:
        if exc.status_code == 404:
            raise HTTPException(
                status_code=404, detail='GitHub repository not found or inaccessible',
            ) from None
        if exc.status_code in {403, 429}:
            raise HTTPException(
                status_code=503, detail='GitHub request limit or access restriction',
            ) from None
        raise HTTPException(status_code=502, detail='GitHub request failed') from None
    except GitHubClientError:
        raise HTTPException(status_code=502, detail='Could not retrieve GitHub repository') from None
