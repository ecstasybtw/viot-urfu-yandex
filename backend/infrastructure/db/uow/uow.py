from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from application.interfaces.repositories.analytics_snapshot_repository_protocol import AnalyticsSnapshotRepositoryProtocol
from application.interfaces.repositories.issue_repository_protocol import IssueRepositoryProtocol
from application.interfaces.repositories.oauth_attempt_repository_protocol import OAuthAttemptRepositoryProtocol
from application.interfaces.repositories.pull_request_repository_protocol import PullRequestRepositoryProtocol
from application.interfaces.repositories.report_repository_protocol import ReportRepositoryProtocol
from application.interfaces.repositories.repository_repository_protocol import RepositoryRepositoryProtocol
from application.interfaces.repositories.repository_tracking_repository_protocol import RepositoryTrackingRepositoryProtocol
from application.interfaces.repositories.sync_task_repository_protocol import SyncTaskRepositoryProtocol
from application.interfaces.repositories.user_repository_protocol import UserRepositoryProtocol
from infrastructure.db.repositories.analytics_snapshot_repository import AnalyticsSnapshotRepository
from infrastructure.db.repositories.issue_repository import IssueRepository
from infrastructure.db.repositories.oauth_attempt_repository import OAuthAttemptRepository
from infrastructure.db.repositories.pull_request_repository import PullRequestRepository
from infrastructure.db.repositories.report_repository import ReportRepository
from infrastructure.db.repositories.repository_repository import RepositoryRepository
from infrastructure.db.repositories.repository_tracking_repository import RepositoryTrackingRepository
from infrastructure.db.repositories.sync_task_repository import SyncTaskRepository
from infrastructure.db.repositories.user_repository import UserRepository


class SqlAlchemyUnitOfWork:
    user_repository: UserRepositoryProtocol
    oauth_attempt_repository: OAuthAttemptRepositoryProtocol
    repository_repository: RepositoryRepositoryProtocol
    repository_tracking_repository: RepositoryTrackingRepositoryProtocol
    pull_request_repository: PullRequestRepositoryProtocol
    issue_repository: IssueRepositoryProtocol
    sync_task_repository: SyncTaskRepositoryProtocol
    analytics_snapshot_repository: AnalyticsSnapshotRepositoryProtocol
    report_repository: ReportRepositoryProtocol

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self.session_factory = session_factory

    async def __aenter__(self) -> Self:
        self.session = self.session_factory()
        self.user_repository = UserRepository(self.session)
        self.oauth_attempt_repository = OAuthAttemptRepository(self.session)
        self.repository_repository = RepositoryRepository(self.session)
        self.repository_tracking_repository = RepositoryTrackingRepository(self.session)
        self.pull_request_repository = PullRequestRepository(self.session)
        self.issue_repository = IssueRepository(self.session)
        self.sync_task_repository = SyncTaskRepository(self.session)
        self.analytics_snapshot_repository = AnalyticsSnapshotRepository(self.session)
        self.report_repository = ReportRepository(self.session)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        try:
            await self.rollback()
        finally:
            await self.session.close()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
