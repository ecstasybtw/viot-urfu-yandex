from fastapi import Depends, Request
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.services.analytics_service import AnalyticsService
from application.services.repository_data_service import RepositoryDataService
from application.services.repository_tracking_service import RepositoryTrackingService
from infrastructure.db.uow.uow import SqlAlchemyUnitOfWork
from infrastructure.integrations.github_client import GitHubClient
from presentation.api.dependencies.http_client_dependency import get_http_session


def get_repository_tracking_service(
    request: Request,
    http_client: AsyncClient = Depends(get_http_session),
) -> RepositoryTrackingService:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return RepositoryTrackingService(
        client=GitHubClient(http_client),
        uow=SqlAlchemyUnitOfWork(session_factory),
    )


def get_repository_data_service(request: Request) -> RepositoryDataService:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return RepositoryDataService(uow=SqlAlchemyUnitOfWork(session_factory))


def get_analytics_service(request: Request) -> AnalyticsService:
    session_factory: async_sessionmaker[AsyncSession] = request.app.state.db_session_factory
    return AnalyticsService(uow=SqlAlchemyUnitOfWork(session_factory))
