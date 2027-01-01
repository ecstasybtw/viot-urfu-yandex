from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.exceptions.auth import AuthorizationError, InvalidTokenError
from application.schemas.auth import CurrentUser
from application.services.auth_service import AuthService
from infrastructure.db.uow.uow import SqlAlchemyUnitOfWork


refresh_bearer = HTTPBearer(auto_error=False, scheme_name='RefreshToken')
access_bearer = HTTPBearer(auto_error=False, scheme_name='AccessToken')


def get_bearer_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(refresh_bearer),
) -> str:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail='Bearer token is required',
            headers={'WWW-Authenticate': 'Bearer', 'Cache-Control': 'no-store'},
        )
    return credentials.credentials


def get_access_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(access_bearer),
) -> str:
    return get_bearer_token(credentials)


def get_auth_service(request: Request) -> AuthService:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return AuthService(SqlAlchemyUnitOfWork(session_factory))


async def get_current_user(
    access_token: str = Depends(get_access_token),
    auth_service: AuthService = Depends(get_auth_service),
) -> CurrentUser:
    try:
        return await auth_service.get_current_user(access_token)
    except (InvalidTokenError, AuthorizationError):
        raise HTTPException(
            status_code=401,
            detail='Invalid or expired access token',
            headers={'WWW-Authenticate': 'Bearer', 'Cache-Control': 'no-store'},
        ) from None
