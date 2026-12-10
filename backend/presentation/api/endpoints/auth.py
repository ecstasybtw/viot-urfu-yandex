from fastapi import APIRouter, Depends, HTTPException, Response

from application.exceptions.auth import InvalidTokenError
from application.schemas.auth import AccessTokenResponse
from application.services.auth_service import AuthService
from presentation.api.dependencies.auth_dependencies import get_auth_service, get_bearer_token


router = APIRouter(prefix='/api/auth', tags=['Auth'])


@router.post(
    '/refresh',
    response_model=AccessTokenResponse,
    responses={401: {'description': 'Missing, invalid or expired refresh token'}},
)
async def refresh_access_token(
    response: Response,
    refresh_token: str = Depends(get_bearer_token),
    service: AuthService = Depends(get_auth_service),
) -> AccessTokenResponse:
    try:
        result = await service.refresh_access_token(refresh_token)
    except InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail='Invalid or expired refresh token',
            headers={'WWW-Authenticate': 'Bearer', 'Cache-Control': 'no-store'},
        ) from None

    response.headers['Cache-Control'] = 'no-store'
    return result
