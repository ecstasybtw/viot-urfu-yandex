from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.services.auth_service import AuthService
from infrastructure.db.uow.uow import SqlAlchemyUnitOfWork


refresh_bearer = HTTPBearer(auto_error=False, scheme_name='RefreshToken')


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


def get_auth_service(request: Request) -> AuthService:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return AuthService(SqlAlchemyUnitOfWork(session_factory))
