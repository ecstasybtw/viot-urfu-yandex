from application.exceptions.github_sync import RepositoryNotFoundError
from application.exceptions.repository import RepositoryTrackingNotFoundError
from application.exceptions.repository_data import IssueNotFoundError, PullRequestNotFoundError
from application.interfaces.uow.uow_protocol import UnitOfWorkProtocol
from application.schemas.repository_data import (
    IssueResponse,
    PullRequestResponse,
    PullRequestReviewResponse,
)
from infrastructure.db.models import PullRequest


class RepositoryDataService:
    def __init__(self, uow: UnitOfWorkProtocol) -> None:
        self.uow = uow

    async def list_pull_requests(self, user_id: int, repository_id: int) -> list[PullRequestResponse]:
        async with self.uow as uow:
            await self._check_access(uow, user_id, repository_id)
            items = await uow.pull_request_repository.list_by_repository_id(repository_id)
            return [PullRequestResponse.model_validate(item) for item in items]

    async def get_pull_request(
        self, user_id: int, repository_id: int, number: int,
    ) -> PullRequestResponse:
        async with self.uow as uow:
            await self._check_access(uow, user_id, repository_id)
            item = await self._get_pull_request(uow, repository_id, number)
            return PullRequestResponse.model_validate(item)

    async def list_reviews(
        self, user_id: int, repository_id: int, number: int,
    ) -> list[PullRequestReviewResponse]:
        async with self.uow as uow:
            await self._check_access(uow, user_id, repository_id)
            pull_request = await self._get_pull_request(uow, repository_id, number)
            items = await uow.pull_request_repository.list_reviews_by_pull_request_id(pull_request.github_id)
            return [PullRequestReviewResponse.model_validate(item) for item in items]

    async def list_issues(self, user_id: int, repository_id: int) -> list[IssueResponse]:
        async with self.uow as uow:
            await self._check_access(uow, user_id, repository_id)
            items = await uow.issue_repository.list_by_repository_id(repository_id)
            return [IssueResponse.model_validate(item) for item in items]

    async def get_issue(self, user_id: int, repository_id: int, number: int) -> IssueResponse:
        async with self.uow as uow:
            await self._check_access(uow, user_id, repository_id)
            item = await uow.issue_repository.get_by_repository_and_number(repository_id, number)
            if item is None:
                raise IssueNotFoundError('Issue not found')
            return IssueResponse.model_validate(item)

    @staticmethod
    async def _check_access(uow: UnitOfWorkProtocol, user_id: int, repository_id: int) -> None:
        tracking = await uow.repository_tracking_repository.get(user_id, repository_id)
        if tracking is None:
            raise RepositoryTrackingNotFoundError('Repository tracking not found')
        repository = await uow.repository_repository.get_by_github_id(repository_id)
        if repository is None:
            raise RepositoryNotFoundError('Tracked repository does not exist')

    @staticmethod
    async def _get_pull_request(uow: UnitOfWorkProtocol, repository_id: int, number: int) -> PullRequest:
        item = await uow.pull_request_repository.get_by_repository_and_number(repository_id, number)
        if item is None:
            raise PullRequestNotFoundError('Pull request not found')
        return item
