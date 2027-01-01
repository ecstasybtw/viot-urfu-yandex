from application.exceptions.analytics import AnalyticsSnapshotNotFoundError
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.schemas.analytics import AnalyticsSnapshotResponse
from application.services.repository_access import require_tracked_repository
from infrastructure.db.models import AnalyticsSnapshot


class AnalyticsService:
    def __init__(self, uow: UnitOfWorkProtocol) -> None:
        self.uow = uow

    async def get_latest(self, user_id: int, repository_id: int) -> AnalyticsSnapshotResponse:
        async with self.uow as uow:
            await require_tracked_repository(uow, user_id, repository_id)
            snapshot = await uow.analytics_snapshot_repository.get_latest_by_repository_id(repository_id)
            if snapshot is None:
                raise AnalyticsSnapshotNotFoundError('Analytics snapshot not found')
            return self._to_response(snapshot)

    async def list_history(
        self, user_id: int, repository_id: int, *, limit: int, offset: int,
    ) -> list[AnalyticsSnapshotResponse]:
        async with self.uow as uow:
            await require_tracked_repository(uow, user_id, repository_id)
            snapshots = await uow.analytics_snapshot_repository.list_by_repository_id(
                repository_id, limit=limit, offset=offset,
            )
            return [self._to_response(snapshot) for snapshot in snapshots]

    @staticmethod
    def _to_response(snapshot: AnalyticsSnapshot) -> AnalyticsSnapshotResponse:
        pr_count = snapshot.open_pr_count + snapshot.merged_pr_count + snapshot.closed_unmerged_pr_count
        issue_count = snapshot.open_issue_count + snapshot.closed_issue_count
        return AnalyticsSnapshotResponse(
            sync_task_id=snapshot.sync_task_id,
            repository_id=snapshot.repository_id,
            created_at=snapshot.created_at,
            open_pr_count=snapshot.open_pr_count,
            merged_pr_count=snapshot.merged_pr_count,
            closed_unmerged_pr_count=snapshot.closed_unmerged_pr_count,
            reviews_count=snapshot.reviews_count,
            reviewed_pr_count=snapshot.reviewed_pr_count,
            open_issue_count=snapshot.open_issue_count,
            closed_issue_count=snapshot.closed_issue_count,
            commented_issue_count=snapshot.commented_issue_count,
            stars_count=snapshot.stars_count,
            forks_count=snapshot.forks_count,
            reviewed_pr_ratio=snapshot.reviewed_pr_count / pr_count if pr_count else None,
            average_reviews_per_pr=snapshot.reviews_count / pr_count if pr_count else None,
            commented_issue_ratio=snapshot.commented_issue_count / issue_count if issue_count else None,
        )
