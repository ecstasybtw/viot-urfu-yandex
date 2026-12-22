from types import TracebackType
from typing import Protocol, Self

from application.interfaces.repositories.analytics_snapshot_repository_protocol import AnalyticsSnapshotRepositoryProtocol
from application.interfaces.repositories.issue_repository_protocol import IssueRepositoryProtocol
from application.interfaces.repositories.oauth_attempt_repository_protocol import OAuthAttemptRepositoryProtocol
from application.interfaces.repositories.pull_request_repository_protocol import PullRequestRepositoryProtocol
from application.interfaces.repositories.report_repository_protocol import ReportRepositoryProtocol
from application.interfaces.repositories.repository_repository_protocol import RepositoryRepositoryProtocol
from application.interfaces.repositories.repository_tracking_repository_protocol import RepositoryTrackingRepositoryProtocol
from application.interfaces.repositories.sync_task_repository_protocol import SyncTaskRepositoryProtocol
from application.interfaces.repositories.user_repository_protocol import UserRepositoryProtocol


class UnitOfWorkProtocol(Protocol):
    user_repository: UserRepositoryProtocol
    oauth_attempt_repository: OAuthAttemptRepositoryProtocol
    repository_repository: RepositoryRepositoryProtocol
    repository_tracking_repository: RepositoryTrackingRepositoryProtocol
    pull_request_repository: PullRequestRepositoryProtocol
    issue_repository: IssueRepositoryProtocol
    sync_task_repository: SyncTaskRepositoryProtocol
    analytics_snapshot_repository: AnalyticsSnapshotRepositoryProtocol
    report_repository: ReportRepositoryProtocol

    async def __aenter__(self) -> Self:
        ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        ...

    async def commit(self) -> None:
        ...

    async def rollback(self) -> None:
        ...
