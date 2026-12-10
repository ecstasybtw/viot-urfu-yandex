from fastapi import Depends, Request
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.services.github_sync_service import GitHubSyncService
from infrastructure.db.uow.uow import SqlAlchemyUnitOfWork
from infrastructure.integrations.github_client import GitHubClient
from presentation.api.dependencies.http_client_dependency import get_http_session


def get_github_sync_service(
    request: Request,
    http_client: AsyncClient = Depends(get_http_session),
) -> GitHubSyncService:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return GitHubSyncService(
        client=GitHubClient(http_client),
        uow=SqlAlchemyUnitOfWork(session_factory),
    )
