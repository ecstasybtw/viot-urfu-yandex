from asyncio import CancelledError
import logging
from datetime import datetime, timedelta, timezone

from pydantic import SecretStr
from sqlalchemy.exc import SQLAlchemyError

from application.exceptions.github import GitHubClientError, GitHubResponseError
from application.exceptions.github_sync import (
    GitHubSyncError,
    InvalidSyncTaskStateError,
    PrivateRepositoryNotSupportedError,
    RepositoryNotFoundError,
    SyncTaskAlreadyRunningError,
    SyncTaskNotFoundError,
)
from application.interfaces.integrations.github_client_protocol import GitHubClientProtocol
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.schemas.github import (
    GitHubIssueResponse,
    GitHubPullRequestResponse,
    GitHubReviewResponse,
)
from infrastructure.db.models import AnalyticsSnapshot, Issue, PullRequest, PullRequestReview
from infrastructure.db.models.task_status import TaskStatus


logger = logging.getLogger(__name__)


class GitHubSyncService:
    def __init__(self, client: GitHubClientProtocol, uow: UnitOfWorkProtocol) -> None:
        self.client = client
        self.uow = uow

    async def sync(
        self, task_id: str, *, access_token: SecretStr | None = None,
        reclaim_after: timedelta | None = None,
    ) -> AnalyticsSnapshot:
        async with self.uow as uow:
            task = await uow.sync_task_repository.get_by_id(task_id)
            if task is None:
                raise SyncTaskNotFoundError('Sync task does not exist')
            if task.status == TaskStatus.COMPLETED:
                snapshot = await uow.analytics_snapshot_repository.get_by_sync_task_id(task_id)
                if snapshot is None:
                    raise InvalidSyncTaskStateError('Completed task has no analytics snapshot')
                await uow.commit()
                return snapshot
            started_at = datetime.now(timezone.utc)
            if task.status == TaskStatus.RUNNING and (
                reclaim_after is None
                or task.started_at is None
                or started_at - task.started_at < reclaim_after
            ):
                raise SyncTaskAlreadyRunningError('Sync task is already running')
            repository = await uow.repository_repository.get_by_github_id(task.repository_id)
            if repository is None:
                raise RepositoryNotFoundError('Repository does not exist')
            repository_id, owner, name = repository.github_id, repository.owner_login, repository.name
            task.status = TaskStatus.RUNNING
            task.started_at = started_at
            task.finished_at = None
            task.error_message = None
            await uow.commit()

        try:
            remote = await self.client.get_repository(owner, name, access_token=access_token)
            if remote.id != repository_id:
                raise GitHubResponseError('GitHub returned a different repository')
            if remote.private:
                raise PrivateRepositoryNotSupportedError('Only public repositories are supported')
            # Deduplicate IDs in case records move between pages during collection.
            pull_requests = list({item.id: item for item in await self.client.get_pull_requests(
                remote.owner.login, remote.name, access_token=access_token,
            )}.values())
            issues = list({item.id: item for item in await self.client.get_issues(
                remote.owner.login, remote.name, access_token=access_token,
            ) if item.pull_request is None}.values())
            reviews: dict[int, list[GitHubReviewResponse]] = {}
            for pull_request in pull_requests:
                reviews[pull_request.id] = list({item.id: item for item in (
                    await self.client.get_pull_request_reviews(
                        remote.owner.login, remote.name, pull_request.number,
                        access_token=access_token,
                    )
                )}.values())

            async with self.uow as uow:
                task = await uow.sync_task_repository.get_by_id(task_id)
                if task is None or task.status != TaskStatus.RUNNING or task.started_at != started_at:
                    raise InvalidSyncTaskStateError('Sync task state changed during collection')
                repository = await uow.repository_repository.get_by_github_id(repository_id)
                if repository is None:
                    raise RepositoryNotFoundError('Repository does not exist')
                repository.owner_login = remote.owner.login
                repository.name = remote.name
                repository.full_name = remote.full_name
                repository.description = remote.description
                repository.html_url = remote.html_url
                repository.is_private = remote.private
                repository.is_archived = remote.archived
                repository.default_branch = remote.default_branch
                repository.stars_count = remote.stargazers_count
                repository.forks_count = remote.forks_count
                repository.created_at = remote.created_at
                repository.updated_at = remote.updated_at
                await self._save_pull_requests(uow, repository_id, pull_requests)
                for pull_request in pull_requests:
                    await self._save_reviews(uow, pull_request.id, reviews[pull_request.id])
                await self._save_issues(uow, repository_id, issues)
                snapshot = self._build_snapshot(
                    task_id, repository_id, pull_requests, issues, reviews,
                    remote.stargazers_count, remote.forks_count,
                )
                await uow.analytics_snapshot_repository.add(snapshot)
                finished_at = datetime.now(timezone.utc)
                repository.last_synced_at = finished_at
                task.status = TaskStatus.COMPLETED
                task.finished_at = finished_at
                await uow.commit()
                return snapshot
        except (GitHubClientError, GitHubSyncError, SQLAlchemyError, CancelledError) as exc:
            if isinstance(exc, CancelledError):
                message = 'Sync execution was interrupted'
            else:
                message = str(exc) if isinstance(exc, (GitHubClientError, GitHubSyncError)) else type(exc).__name__
            try:
                await self._mark_failed(task_id, started_at, message)
            except (GitHubSyncError, SQLAlchemyError):
                logger.exception('Could not mark GitHub sync task %s as failed', task_id)
            raise

    async def _mark_failed(self, task_id: str, started_at: datetime, message: str) -> None:
        async with self.uow as uow:
            task = await uow.sync_task_repository.get_by_id(task_id)
            if task is None or task.status != TaskStatus.RUNNING or task.started_at != started_at:
                raise InvalidSyncTaskStateError('Cannot mark a different sync attempt as failed')
            task.status = TaskStatus.FAILED
            task.error_message = message
            task.finished_at = datetime.now(timezone.utc)
            await uow.commit()

    @staticmethod
    async def _save_pull_requests(
        uow: UnitOfWorkProtocol, repository_id: int, items: list[GitHubPullRequestResponse],
    ) -> None:
        existing = {item.github_id: item for item in (
            await uow.pull_request_repository.get_by_github_ids([item.id for item in items])
        )}
        new: list[PullRequest] = []
        for item in items:
            model = existing.get(item.id)
            if model is None:
                model = PullRequest(github_id=item.id, repository_id=repository_id)
                new.append(model)
            elif model.repository_id != repository_id:
                raise GitHubResponseError('Pull request belongs to a different repository')
            model.number = item.number
            model.title = item.title
            model.html_url = item.html_url
            model.author_id = item.user.id if item.user else None
            model.author_login = item.user.login if item.user else None
            model.state = item.state
            model.is_draft = item.draft
            model.created_at = item.created_at
            model.updated_at = item.updated_at
            model.closed_at = item.closed_at
            model.merged_at = item.merged_at
        await uow.pull_request_repository.add_many(new)

    @staticmethod
    async def _save_reviews(
        uow: UnitOfWorkProtocol, pull_request_id: int, items: list[GitHubReviewResponse],
    ) -> None:
        existing = {item.github_id: item for item in (
            await uow.pull_request_repository.list_reviews_by_pull_request_id(pull_request_id)
        )}
        new: list[PullRequestReview] = []
        for item in items:
            model = existing.pop(item.id, None)
            if model is None:
                model = PullRequestReview(github_id=item.id, pull_request_id=pull_request_id)
                new.append(model)
            model.author_id = item.user.id if item.user else None
            model.author_login = item.user.login if item.user else None
            model.state = item.state
            model.html_url = item.html_url
            model.submitted_at = item.submitted_at
        for model in existing.values():
            await uow.pull_request_repository.delete_review(model)
        await uow.pull_request_repository.add_reviews(new)

    @staticmethod
    async def _save_issues(
        uow: UnitOfWorkProtocol, repository_id: int, items: list[GitHubIssueResponse],
    ) -> None:
        existing = {item.github_id: item for item in (
            await uow.issue_repository.get_by_github_ids([item.id for item in items])
        )}
        new: list[Issue] = []
        for item in items:
            model = existing.get(item.id)
            if model is None:
                model = Issue(github_id=item.id, repository_id=repository_id)
                new.append(model)
            elif model.repository_id != repository_id:
                raise GitHubResponseError('Issue belongs to a different repository')
            model.number = item.number
            model.title = item.title
            model.html_url = item.html_url
            model.author_id = item.user.id if item.user else None
            model.author_login = item.user.login if item.user else None
            model.state = item.state
            model.comments_count = item.comments
            model.created_at = item.created_at
            model.updated_at = item.updated_at
            model.closed_at = item.closed_at
        await uow.issue_repository.add_many(new)

    @staticmethod
    def _build_snapshot(
        task_id: str, repository_id: int, pull_requests: list[GitHubPullRequestResponse],
        issues: list[GitHubIssueResponse], reviews: dict[int, list[GitHubReviewResponse]],
        stars_count: int, forks_count: int,
    ) -> AnalyticsSnapshot:
        submitted = {
            pull_request_id: [review for review in items
                              if review.state != 'PENDING' and review.submitted_at is not None]
            for pull_request_id, items in reviews.items()
        }
        return AnalyticsSnapshot(
            sync_task_id=task_id,
            repository_id=repository_id,
            open_pr_count=sum(item.state == 'open' for item in pull_requests),
            merged_pr_count=sum(item.merged_at is not None for item in pull_requests),
            closed_unmerged_pr_count=sum(
                item.state == 'closed' and item.merged_at is None for item in pull_requests
            ),
            reviews_count=sum(len(items) for items in submitted.values()),
            reviewed_pr_count=sum(bool(items) for items in submitted.values()),
            open_issue_count=sum(item.state == 'open' for item in issues),
            closed_issue_count=sum(item.state == 'closed' for item in issues),
            commented_issue_count=sum(item.comments > 0 for item in issues),
            stars_count=stars_count,
            forks_count=forks_count,
        )
