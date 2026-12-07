from fastapi import Depends, Request
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.services.github_oauth_service import GitHubOAuthService
from infrastructure.db.uow.uow import SqlAlchemyUnitOfWork
from infrastructure.integrations.github_client import GitHubClient
from presentation.api.dependencies.http_client_dependency import get_http_session


def get_github_oauth_service(
    request: Request,
    http_client: AsyncClient = Depends(get_http_session),
) -> GitHubOAuthService:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return GitHubOAuthService(
        client=GitHubClient(http_client),
        uow=SqlAlchemyUnitOfWork(session_factory),
    )
